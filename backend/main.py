from __future__ import annotations

import asyncio
# Dependencies: pip install fastapi uvicorn pydantic python-multipart edge-tts
import base64
import contextlib
import io
import json
import logging
import os
import re
import tempfile
import time
import traceback
import uuid
import zipfile
from pathlib import Path
from typing import Any, AsyncIterator, Dict, List
from urllib import parse as urllib_parse
from xml.etree import ElementTree

import httpx
from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Query, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi import Response
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.config import PROJECT_ROOT, load_settings
from backend.doubao_audio_client import DoubaoAudioClient
from backend.langgraph import build_resume_editor_graph, create_initial_resume_state, ensure_resume_data
from backend.langgraph.interview_graph import build_graph
from backend.langgraph.state import InterviewState
from backend.qwen_audio_client import QwenAudioClient
from backend.services.agentic_interview import AgenticInterviewService
from backend.services.ai_search_service import (
    AISearchService,
    AISearchServiceError,
    _build_deep_followup_variants,
    _build_query_variants,
    _build_video_query_variants,
    _clean_text,
    _normalize_mode,
    _partial_success_threshold,
    _resolve_role,
)
from backend.services.asr import run_asr
from backend.services.audio_utils import decode_pcm16_base64, wav_bytes_from_base64_chunks
from backend.services.interview_prediction_provider import (
    PredictionRuntimeConfig,
    build_interview_prediction_provider,
)
from backend.services.interview_prediction_fallback_bank import InterviewPredictionFallbackQuestionBank
from backend.services.interview_prediction_types import (
    PredictionConfig,
    ResumeAnalysisInput,
    ResumeAnalysisResult,
    ResumeInterviewPredictionSession,
    normalize_prediction_config,
    normalize_resume_analysis_input,
)
from backend.services.knowledge import KnowledgeBase
from backend.services.local_resume_import_adapter import build_resume_analysis_input_from_upload
from backend.services.metrics import estimate_speech_metrics
from backend.services.resume_agent import ResumeAgent
from backend.services.resume_ocr_provider import OcrRuntimeConfig, build_resume_ocr_provider
from backend.services.resume_interview_prediction_service import ResumeInterviewPredictionService
from backend.services.resume_polish import ResumePolishService, detect_polish_request
from backend.services.storage import InterviewStorage
from backend.services.temp_resume_store import TempResumeStore
from backend.services.tts import run_tts
from backend.siliconflow_client import SFError, SiliconFlowClient
from interview_system.backend.api.router import router as interview_assistant_router

try:
    import edge_tts
except ImportError:  # pragma: no cover - 未安装时走 Qwen TTS 或提示缺依赖
    edge_tts = None  # type: ignore[assignment]

try:
    from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI
except ImportError:  # pragma: no cover - 依赖缺失时允许服务启动，但相关接口会返回清晰错误
    AsyncOpenAI = None  # type: ignore[assignment]
    APIConnectionError = APIStatusError = APITimeoutError = Exception  # type: ignore[misc,assignment]


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(interview_assistant_router)
settings = load_settings()
llm_client = SiliconFlowClient(settings.sf_api_key, settings.sf_api_base)


def _doubao_audio_available() -> bool:
    return bool(
        settings.doubao_realtime_app_id
        and settings.doubao_realtime_access_token
        and settings.doubao_realtime_secret_key
    )


AUDIO_PROVIDER = "doubao" if _doubao_audio_available() else "qwen"

if AUDIO_PROVIDER == "doubao":
    audio_client = DoubaoAudioClient(
        app_id=settings.doubao_realtime_app_id,
        access_token=settings.doubao_realtime_access_token,
        secret_key=settings.doubao_realtime_secret_key,
        ws_url=settings.doubao_realtime_ws_url,
        resource_id=settings.doubao_realtime_resource_id,
        app_key=settings.doubao_realtime_app_key,
        model=settings.doubao_realtime_model,
        speaker=settings.doubao_realtime_speaker,
    )
else:
    audio_client = QwenAudioClient(
        settings.qwen_audio_api_key,
        settings.qwen_audio_compat_base,
        settings.qwen_audio_http_base,
    )


def _audio_provider_ready() -> bool:
    if AUDIO_PROVIDER == "doubao":
        return _doubao_audio_available()
    return bool(settings.qwen_audio_api_key)


def _audio_asr_model() -> str:
    if AUDIO_PROVIDER == "doubao":
        return settings.doubao_realtime_model
    return settings.qwen_asr_model


def _audio_tts_model() -> str:
    if AUDIO_PROVIDER == "doubao":
        return settings.doubao_realtime_model
    return settings.qwen_tts_model


def _audio_tts_voice() -> str:
    if AUDIO_PROVIDER == "doubao":
        return settings.doubao_realtime_speaker
    return settings.qwen_tts_voice


def _audio_tts_language_type() -> str:
    if AUDIO_PROVIDER == "doubao":
        return "Chinese"
    return settings.qwen_tts_language_type


def _audio_provider_label() -> str:
    if AUDIO_PROVIDER == "doubao":
        return "doubao_realtime"
    return "qwen_dashscope"
storage = InterviewStorage(settings.db_path)
storage.init_db()
resume_context_store = TempResumeStore(
    ttl_seconds=int(os.getenv("RESUME_CONTEXT_TTL_SECONDS", "3600")),
    max_items=int(os.getenv("RESUME_CONTEXT_MAX_ITEMS", "512")),
    max_text_length=12000,
)
FRONTEND_DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"
question_bank: KnowledgeBase | None = None
question_bank_error: str | None = None
rest_agent: AgenticInterviewService | None = None
rest_agent_error: str | None = None
ai_search_service: AISearchService | None = None

try:
    question_bank = KnowledgeBase.load_default()
except Exception as exc:
    question_bank = None
    question_bank_error = str(exc)

if question_bank is not None:
    try:
        rest_agent = AgenticInterviewService(
            knowledge_base=question_bank,
            api_key=settings.sf_api_key,
            base_url=settings.sf_api_base,
            model_name=settings.sf_llm_model,
            timeout_seconds=settings.sf_llm_timeout_seconds,
        )
    except Exception as exc:
        rest_agent = None
        rest_agent_error = str(exc)
else:
    rest_agent_error = question_bank_error

logger = logging.getLogger(__name__)


def _interview_prediction_debug_enabled(request: Request) -> bool:
    return request.headers.get("x-interview-prediction-debug", "").strip().lower() in {"1", "true", "yes", "on"}


def _interview_prediction_debug_log(request_id: str, enabled: bool, stage: str, **payload: Any) -> None:
    if not enabled:
        return
    try:
        logger.info(
            "[InterviewPrediction][%s][%s] %s",
            request_id,
            stage,
            json.dumps(payload, ensure_ascii=False, default=str),
        )
    except Exception:
        logger.info("[InterviewPrediction][%s][%s] %s", request_id, stage, payload)

DEFAULT_DUAL_AGENT_OPENAI_BASE_URL = "https://api.openai.com/v1"
DEFAULT_DUAL_AGENT_MODEL = "gpt-4o-mini"
DEFAULT_DUAL_AGENT_NEXT_STRATEGY = "从候选人最新回答里选择一个最值得深挖的技术点继续追问。"
SHORT_TERM_MEMORY_LIMIT = 6


class CandidateProfile(BaseModel):
    """
    候选人的动态 JSON 草稿本。
    这个对象由后台 Shadow Agent 持续维护，主面试官每次只读取它的最新快照，
    从而避免把所有历史聊天记录无脑拼进上下文。
    """

    basic_info: str = Field(default="", description="候选人基本信息")
    mastery_skills: Dict[str, str] = Field(default_factory=dict, description="技能掌握度字典")
    vulnerability_tags: List[str] = Field(default_factory=list, description="技术漏洞/薄弱点标签")
    next_strategy: str = Field(
        default=DEFAULT_DUAL_AGENT_NEXT_STRATEGY,
        description="下一步面试策略或追问方向",
    )

    model_config = ConfigDict(extra="ignore")


class CandidateProfilePatch(BaseModel):
    """
    LLM 返回的档案补丁。
    之所以单独定义 Patch，而不是强制要求 LLM 每次回完整对象，
    是为了在 JSON 缺字段时也能安全合并，提升线上健壮性。
    """

    basic_info: str | None = Field(default=None)
    mastery_skills: Dict[str, str] | None = Field(default=None)
    vulnerability_tags: List[str] | None = Field(default=None)
    next_strategy: str | None = Field(default=None)

    model_config = ConfigDict(extra="ignore")


class DualAgentChatRequest(BaseModel):
    """
    双智能体聊天接口请求体。
    candidate_answer 在首轮可为空，此时系统会直接生成开场问题。
    """

    candidate_answer: str = Field(default="", description="候选人刚刚的回答文本")

    @field_validator("candidate_answer")
    @classmethod
    def normalize_candidate_answer(cls, value: str) -> str:
        return " ".join(str(value or "").split()).strip()


class DualAgentChatResponse(BaseModel):
    interviewer_question: str = Field(..., description="主面试官的下一句追问")
    profile_update_scheduled: bool = Field(..., description="是否已挂载后台档案更新任务")
    memory_message_count: int = Field(..., description="当前短期记忆中的消息条数")


def _resolve_dual_agent_api_key() -> str:
    return (
        os.getenv("DUAL_AGENT_API_KEY")
        or os.getenv("OPENAI_API_KEY")
        or settings.sf_api_key
    ).strip()


def _resolve_dual_agent_base_url(api_key: str) -> str:
    configured_base_url = (
        os.getenv("DUAL_AGENT_BASE_URL")
        or os.getenv("OPENAI_BASE_URL")
    )
    if configured_base_url:
        return configured_base_url.strip()
    if api_key and api_key == settings.sf_api_key and settings.sf_api_base:
        return settings.sf_api_base
    return DEFAULT_DUAL_AGENT_OPENAI_BASE_URL


def _resolve_dual_agent_model(api_key: str, base_url: str) -> str:
    explicit_model = (
        os.getenv("DUAL_AGENT_MODEL")
        or os.getenv("OPENAI_MODEL")
    )
    if explicit_model:
        return explicit_model.strip()
    if api_key and api_key == settings.sf_api_key and base_url == settings.sf_api_base and settings.sf_llm_model:
        return settings.sf_llm_model
    return DEFAULT_DUAL_AGENT_MODEL


DUAL_AGENT_API_KEY = _resolve_dual_agent_api_key()
DUAL_AGENT_BASE_URL = _resolve_dual_agent_base_url(DUAL_AGENT_API_KEY)
DUAL_AGENT_MODEL = _resolve_dual_agent_model(DUAL_AGENT_API_KEY, DUAL_AGENT_BASE_URL)


def _build_dual_agent_client() -> AsyncOpenAI | None:
    if AsyncOpenAI is None:
        return None
    if not DUAL_AGENT_API_KEY:
        return None
    return AsyncOpenAI(
        api_key=DUAL_AGENT_API_KEY,
        base_url=DUAL_AGENT_BASE_URL,
        timeout=max(15.0, settings.sf_llm_timeout_seconds),
    )


dual_agent_client = _build_dual_agent_client()

# 全局状态仅在单进程 worker 内共享；如果未来切多 worker，可把这里替换成 Redis/DB。
global_profile = CandidateProfile()
short_term_memory: List[Dict[str, str]] = []
latest_interviewer_question = ""
dual_agent_state_lock = asyncio.Lock()


def _profile_to_json(profile: CandidateProfile) -> str:
    return json.dumps(profile.model_dump(), ensure_ascii=False, indent=2)


def _memory_to_json(memory: List[Dict[str, str]]) -> str:
    return json.dumps(memory, ensure_ascii=False, indent=2)


def _normalize_string_list(values: Any) -> List[str]:
    if not isinstance(values, list):
        return []
    normalized: List[str] = []
    seen: set[str] = set()
    for item in values:
        cleaned = " ".join(str(item or "").split()).strip()
        if not cleaned or cleaned in seen:
            continue
        normalized.append(cleaned)
        seen.add(cleaned)
    return normalized


def _normalize_skill_map(values: Any) -> Dict[str, str]:
    if not isinstance(values, dict):
        return {}
    normalized: Dict[str, str] = {}
    for raw_key, raw_value in values.items():
        key = " ".join(str(raw_key or "").split()).strip()
        value = " ".join(str(raw_value or "").split()).strip()
        if key and value:
            normalized[key] = value
    return normalized


def _deduplicate_preserve_order(items: List[str]) -> List[str]:
    deduplicated: List[str] = []
    seen: set[str] = set()
    for item in items:
        if item in seen:
            continue
        deduplicated.append(item)
        seen.add(item)
    return deduplicated


def _merge_candidate_profile(current: CandidateProfile, patch: CandidateProfilePatch) -> CandidateProfile:
    new_basic_info = " ".join(str(patch.basic_info or "").split()).strip()
    new_next_strategy = " ".join(str(patch.next_strategy or "").split()).strip()

    merged_skills = (
        _normalize_skill_map(patch.mastery_skills)
        if patch.mastery_skills is not None
        else dict(current.mastery_skills)
    )
    merged_tags = (
        _deduplicate_preserve_order(_normalize_string_list(patch.vulnerability_tags))
        if patch.vulnerability_tags is not None
        else list(current.vulnerability_tags)
    )

    return CandidateProfile(
        basic_info=new_basic_info or current.basic_info,
        mastery_skills=merged_skills,
        vulnerability_tags=merged_tags,
        next_strategy=new_next_strategy or current.next_strategy or DEFAULT_DUAL_AGENT_NEXT_STRATEGY,
    )


def _extract_json_object(raw_text: str) -> Dict[str, Any]:
    """
    尽最大努力从模型输出中抽取 JSON。
    即使模型偶发地包上 ```json 代码块，或前后夹杂少量解释文本，也尽量恢复。
    """

    cleaned = str(raw_text or "").strip()
    if not cleaned:
        raise ValueError("模型返回了空文本，无法解析 JSON。")

    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char != "{":
            continue
        try:
            parsed, _ = decoder.raw_decode(cleaned[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed

    raise ValueError(f"未能从模型输出中提取 JSON：{cleaned[:200]}")


def _is_json_mode_not_supported_error(exc: Exception) -> bool:
    message = str(exc).lower()
    json_mode_markers = ("response_format", "json_object", "unsupported", "not support", "invalid param")
    return all(marker in message for marker in ("response_format", "json")) or any(
        marker in message for marker in json_mode_markers
    )


def _extract_chat_text(response: Any) -> str:
    choices = getattr(response, "choices", None) or []
    if not choices:
        raise RuntimeError("大模型没有返回可用的 choices。")
    message = getattr(choices[0], "message", None)
    if message is None:
        raise RuntimeError("大模型返回缺少 message。")
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            text = getattr(item, "text", None)
            if text:
                parts.append(str(text))
        return "\n".join(parts).strip()
    return str(content or "").strip()


def _dual_agent_config_error() -> str:
    if AsyncOpenAI is None:
        return "openai SDK 未安装，请先执行 `pip install openai`。"
    if not DUAL_AGENT_API_KEY:
        return "未检测到 API Key，请设置 `OPENAI_API_KEY` 或 `DUAL_AGENT_API_KEY`。"
    if not DUAL_AGENT_MODEL:
        return "未检测到模型名，请设置 `OPENAI_MODEL` 或 `DUAL_AGENT_MODEL`。"
    return ""


async def _call_dual_agent_llm(
    messages: List[Dict[str, str]],
    *,
    temperature: float,
    max_tokens: int,
    require_json: bool = False,
) -> str:
    """
    统一封装主面试官和 Shadow Agent 的 OpenAI 调用。
    当 JSON 模式不被当前兼容端点支持时，会自动回退到纯 prompt 约束模式。
    """

    config_error = _dual_agent_config_error()
    if config_error:
        raise RuntimeError(config_error)
    if dual_agent_client is None:
        raise RuntimeError("OpenAI 客户端初始化失败，请检查 API Key / Base URL 配置。")

    request_kwargs: Dict[str, Any] = {
        "model": DUAL_AGENT_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    for attempt in range(2):
        try:
            if require_json and attempt == 0:
                request_kwargs["response_format"] = {"type": "json_object"}
            else:
                request_kwargs.pop("response_format", None)

            response = await dual_agent_client.chat.completions.create(**request_kwargs)
            content = _extract_chat_text(response)
            if not content:
                raise RuntimeError("大模型返回为空，无法继续面试流程。")
            return content
        except (APITimeoutError, APIConnectionError, APIStatusError):
            raise
        except Exception as exc:
            if require_json and attempt == 0 and _is_json_mode_not_supported_error(exc):
                logger.warning("当前模型端点可能不支持 JSON 模式，已自动回退到 prompt 约束模式。error=%s", exc)
                continue
            raise

    raise RuntimeError("大模型调用失败，未获得有效结果。")


def _build_main_agent_messages(
    *,
    candidate_answer: str,
    profile_snapshot: CandidateProfile,
    memory_snapshot: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    system_prompt = f"""
你是 AI 模拟面试系统里的主面试官。
你的目标只有一个：参考候选人的动态档案和最近 3 轮短期记忆，给出下一句自然、口语化、推进式的面试追问。

必须遵守以下规则：
1. 优先执行档案中的 next_strategy，但不要生硬地把字段名念出来。
2. 只输出面试官接下来会说的话，不要输出 JSON、标题、括号说明或分析过程。
3. 问法要像真实技术面试，简洁、自然、带一点追问压力，但不要攻击性表达。
4. 如果 candidate_answer 为空，说明这是开场轮，请生成第一道破冰且专业的技术问题。
5. 如果候选人回答含糊、跑题或明显暴露薄弱点，请围绕薄弱点继续追问。
6. 你的提问必须让候选人容易接着回答，不要一次抛太多小问题。

当前动态档案：
{_profile_to_json(profile_snapshot)}

最近短期记忆（最近 3 轮，滑动窗口）：
{_memory_to_json(memory_snapshot)}
""".strip()

    user_prompt = f"""
候选人刚刚的最新输入：
{candidate_answer or "（首轮开场，候选人尚未作答）"}

请你直接给出下一句面试官的话。
""".strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def _build_shadow_agent_messages(
    *,
    profile_snapshot: CandidateProfile,
    latest_q: str,
    latest_a: str,
) -> List[Dict[str, str]]:
    system_prompt = """
你是一个后台面试评估专家，也是一个只输出 JSON 的档案维护器。
你的任务是根据“最新一组问答”和“当前候选人档案”更新草稿本，提炼技术亮点、漏洞和下一轮追问策略。

严格要求：
1. 只允许输出一个 JSON 对象，不允许输出解释、Markdown、代码块或额外文本。
2. JSON 必须包含以下键：basic_info, mastery_skills, vulnerability_tags, next_strategy。
3. mastery_skills 的 value 请尽量简短，例如：精通、熟悉、一般、薄弱、待确认。
4. vulnerability_tags 请输出简洁标签数组，例如：["并发细节薄弱", "Redis 持久化理解不完整"]。
5. next_strategy 必须是下一轮主考官最值得追问的方向，要求具体、可执行。
6. 你收到的是“当前完整档案”，请返回“更新后的完整档案”，不是只返回增量。
""".strip()

    user_prompt = f"""
当前候选人档案：
{_profile_to_json(profile_snapshot)}

最新一轮问答：
面试官问题：{latest_q}
候选人回答：{latest_a}

现在请输出更新后的完整 JSON 档案。
""".strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


async def update_profile_background(latest_q: str, latest_a: str) -> None:
    """
    Shadow Agent：后台静默更新候选人档案。
    这个任务不阻塞前台接口响应速度，即便失败也不会影响主流程返回下一题。
    """

    global global_profile

    normalized_q = " ".join(str(latest_q or "").split()).strip()
    normalized_a = " ".join(str(latest_a or "").split()).strip()
    if not normalized_q or not normalized_a:
        return

    try:
        async with dual_agent_state_lock:
            profile_snapshot = global_profile.model_copy(deep=True)

        raw_json = await _call_dual_agent_llm(
            _build_shadow_agent_messages(
                profile_snapshot=profile_snapshot,
                latest_q=normalized_q,
                latest_a=normalized_a,
            ),
            temperature=0.1,
            max_tokens=700,
            require_json=True,
        )

        parsed_payload = _extract_json_object(raw_json)
        parsed_skills = parsed_payload.get("mastery_skills")
        parsed_tags = parsed_payload.get("vulnerability_tags")
        patch = CandidateProfilePatch.model_validate(
            {
                "basic_info": parsed_payload.get("basic_info"),
                "mastery_skills": _normalize_skill_map(parsed_skills) if parsed_skills is not None else None,
                "vulnerability_tags": _normalize_string_list(parsed_tags) if parsed_tags is not None else None,
                "next_strategy": parsed_payload.get("next_strategy"),
            }
        )

        async with dual_agent_state_lock:
            global_profile = _merge_candidate_profile(global_profile, patch)
            profile_after_update = global_profile.model_copy(deep=True)

        logger.info(
            "[ShadowAgent] 档案更新完成。next_strategy=%s, vulnerabilities=%s",
            profile_after_update.next_strategy,
            profile_after_update.vulnerability_tags,
        )
    except Exception as exc:
        logger.warning("[ShadowAgent] 档案更新失败，将保留旧档案。error=%s", exc, exc_info=True)


async def llm_generate(prompt: str) -> str:
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            if not settings.sf_api_key:
                raise SFError(message="SF_API_KEY missing for LLM", status_code=401)
            if not settings.sf_llm_model:
                raise SFError(
                    message="SF_LLM_MODEL missing for LLM. For Doubao Ark, use your inference endpoint ID such as ep-xxxxxx.",
                    status_code=400,
                )
            return await asyncio.wait_for(
                llm_client.text_generation(settings.sf_llm_model, prompt),
                timeout=settings.sf_llm_timeout_seconds,
            )
        except SFError as exc:
            last_error = exc
            print(f"[llm_generate] llm error={exc.message}, status={exc.status_code}, payload={exc.payload}")
        except Exception as exc:
            last_error = exc
            print(f"[llm_generate] llm exception type={type(exc).__name__}, detail={exc!r}")
            print(traceback.format_exc())
        if attempt == 0:
            await asyncio.sleep(0.4)
    if isinstance(last_error, SFError):
        raise last_error
    error_name = type(last_error).__name__ if last_error else "UnknownError"
    error_detail = str(last_error).strip() if last_error else ""
    if error_detail:
        raise RuntimeError(f"LLM call failed ({error_name}): {error_detail}")
    raise RuntimeError(f"LLM call failed ({error_name})")


AI_SEARCH_SYSTEM_PROMPT = (
    "You are 云端伯乐 AI, a knowledgeable and clear research assistant.\n"
    "Reply in natural Simplified Chinese.\n"
    "Follow the user's actual topic and intent instead of forcing a fixed template.\n"
    "Use short readable paragraphs, clean lists, and natural transitions.\n"
    "Do not use fake politeness, process narration, or study-note boilerplate.\n"
    "Sound calm, professional, and easy to follow, similar to a polished native AI assistant.\n"
    "Stay grounded in the provided sources and do not invent references."
)


async def ai_search_llm_generate(prompt: str) -> str:
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            if not settings.sf_api_key:
                raise SFError(message="SF_API_KEY missing for LLM", status_code=401)
            if not settings.sf_llm_model:
                raise SFError(
                    message="SF_LLM_MODEL missing for LLM. For Doubao Ark, use your inference endpoint ID such as ep-xxxxxx.",
                    status_code=400,
                )
            return await asyncio.wait_for(
                llm_client.text_generation(
                    settings.sf_llm_model,
                    prompt,
                    system_prompt=AI_SEARCH_SYSTEM_PROMPT,
                    max_tokens=1200,
                    temperature=0.55,
                    top_p=0.9,
                    presence_penalty=0.0,
                    frequency_penalty=0.0,
                ),
                timeout=max(20, settings.sf_llm_timeout_seconds),
            )
        except SFError as exc:
            last_error = exc
            print(f"[ai_search_llm_generate] llm error={exc.message}, status={exc.status_code}, payload={exc.payload}")
        except Exception as exc:
            last_error = exc
            print(f"[ai_search_llm_generate] llm exception type={type(exc).__name__}, detail={exc!r}")
            print(traceback.format_exc())
        if attempt == 0:
            await asyncio.sleep(0.4)
    if isinstance(last_error, SFError):
        raise last_error
    error_name = type(last_error).__name__ if last_error else "UnknownError"
    error_detail = str(last_error).strip() if last_error else ""
    if error_detail:
        raise RuntimeError(f"AI search LLM call failed ({error_name}): {error_detail}")
    raise RuntimeError(f"AI search LLM call failed ({error_name})")


async def ai_search_llm_generate_stream(
    prompt: str,
    *,
    max_tokens: int = 1200,
    temperature: float = 0.55,
    top_p: float = 0.9,
) -> AsyncIterator[str]:
    if not settings.sf_api_key:
        raise SFError(message="SF_API_KEY missing for LLM", status_code=401)
    if not settings.sf_llm_model:
        raise SFError(
            message="SF_LLM_MODEL missing for LLM. For Doubao Ark, use your inference endpoint ID such as ep-xxxxxx.",
            status_code=400,
        )
    async for chunk in llm_client.text_generation_stream(
        settings.sf_llm_model,
        prompt,
        system_prompt=AI_SEARCH_SYSTEM_PROMPT,
        max_tokens=max_tokens,
        temperature=temperature,
        top_p=top_p,
        presence_penalty=0.0,
        frequency_penalty=0.0,
    ):
        yield chunk


try:
    ai_search_service = AISearchService(
        llm_generate=ai_search_llm_generate,
        tavily_api_key=settings.tavily_api_key,
    )
except Exception:
    ai_search_service = AISearchService(
        tavily_api_key=settings.tavily_api_key,
    )



async def resume_agent_chat_completion(
    *,
    messages: List[Dict[str, Any]],
    tools: List[Dict[str, Any]] | None = None,
    tool_choice: Any = None,
    temperature: float = 0.2,
    max_tokens: int | None = None,
    response_format: Dict[str, Any] | None = None,
) -> Any:
    config_error = _dual_agent_config_error()
    if config_error:
        raise RuntimeError(config_error)
    if dual_agent_client is None:
        raise RuntimeError("OpenAI 客户端初始化失败，请检查 API Key / Base URL 配置。")

    request_kwargs: Dict[str, Any] = {
        "model": DUAL_AGENT_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens if max_tokens is not None else settings.resume_agent_max_tokens,
    }
    if tools:
        request_kwargs["tools"] = tools
        if tool_choice is not None:
            request_kwargs["tool_choice"] = tool_choice
    if response_format is not None:
        request_kwargs["response_format"] = response_format

    last_error: Exception | None = None
    for attempt in range(2):
        try:
            return await dual_agent_client.chat.completions.create(**request_kwargs)
        except (APITimeoutError, APIConnectionError, APIStatusError):
            raise
        except Exception as exc:
            last_error = exc
            if attempt == 0:
                await asyncio.sleep(0.4)

    error_name = type(last_error).__name__ if last_error else "UnknownError"
    error_detail = str(last_error).strip() if last_error else ""
    if error_detail:
        raise RuntimeError(f"Resume agent tool call failed ({error_name}): {error_detail}")
    raise RuntimeError(f"Resume agent tool call failed ({error_name})")


def _extract_resume_agent_stream_chunk_text(chunk: Any) -> str:
    choices = getattr(chunk, "choices", None) or []
    if not choices:
        return ""

    choice = choices[0]
    delta = getattr(choice, "delta", None)
    if delta is None and isinstance(choice, dict):
        delta = choice.get("delta")
    if delta is None:
        return ""

    content = getattr(delta, "content", None)
    if content is None and isinstance(delta, dict):
        content = delta.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            text = getattr(item, "text", None)
            if text:
                parts.append(str(text))
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        return "".join(parts)
    return str(content or "")


async def resume_agent_chat_completion_stream(
    *,
    messages: List[Dict[str, Any]],
    temperature: float = 0.2,
    max_tokens: int | None = None,
    response_format: Dict[str, Any] | None = None,
) -> AsyncIterator[str]:
    config_error = _dual_agent_config_error()
    if config_error:
        raise RuntimeError(config_error)
    if dual_agent_client is None:
        raise RuntimeError("OpenAI 客户端初始化失败，请检查 API Key / Base URL 配置。")

    request_kwargs: Dict[str, Any] = {
        "model": DUAL_AGENT_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens if max_tokens is not None else settings.resume_agent_max_tokens,
        "stream": True,
    }
    if response_format is not None:
        request_kwargs["response_format"] = response_format

    stream = await dual_agent_client.chat.completions.create(**request_kwargs)
    async for chunk in stream:
        text = _extract_resume_agent_stream_chunk_text(chunk)
        if text:
            yield text


resume_agent = ResumeAgent(
    llm_chat=resume_agent_chat_completion,
    llm_chat_stream=resume_agent_chat_completion_stream,
    model_timeout_seconds=settings.sf_llm_timeout_seconds,
    chat_max_tokens=settings.resume_agent_max_tokens,
)
resume_polish_service = ResumePolishService(
    llm_chat=resume_agent_chat_completion,
    model_timeout_seconds=settings.sf_llm_timeout_seconds,
    chat_max_tokens=settings.resume_agent_max_tokens,
)
resume_ocr_provider = build_resume_ocr_provider(
    OcrRuntimeConfig(
        provider=settings.resume_ocr_provider,
        base_url=settings.resume_ocr_base_url,
        api_key=settings.resume_ocr_api_key,
        model=settings.resume_ocr_model,
        timeout_ms=settings.resume_ocr_timeout_ms,
    )
)
INTERVIEW_PREDICTION_ANALYSIS_TIMEOUT_SECONDS = max(180.0, settings.sf_llm_timeout_seconds)
INTERVIEW_PREDICTION_GENERATION_TIMEOUT_SECONDS = max(300.0, settings.sf_llm_timeout_seconds)

resume_analysis_provider = build_interview_prediction_provider(
    PredictionRuntimeConfig(
        provider=settings.resume_analysis_provider,
        base_url=settings.resume_analysis_base_url,
        api_key=settings.resume_analysis_api_key,
        model=settings.resume_analysis_model,
        temperature=settings.resume_analysis_temperature,
        max_tokens=settings.resume_analysis_max_tokens,
        use_json_mode=settings.resume_analysis_use_json_mode,
        use_strict_tools=settings.resume_analysis_use_strict_tools,
        timeout_seconds=INTERVIEW_PREDICTION_ANALYSIS_TIMEOUT_SECONDS,
    )
)
resume_prediction_provider = build_interview_prediction_provider(
    PredictionRuntimeConfig(
        provider=settings.resume_prediction_provider,
        base_url=settings.resume_prediction_base_url,
        api_key=settings.resume_prediction_api_key,
        model=settings.resume_prediction_model,
        temperature=settings.resume_prediction_temperature,
        max_tokens=settings.resume_prediction_max_tokens,
        use_json_mode=settings.resume_prediction_use_json_mode,
        use_strict_tools=settings.resume_prediction_use_strict_tools,
        timeout_seconds=INTERVIEW_PREDICTION_GENERATION_TIMEOUT_SECONDS,
    )
)
resume_interview_prediction_service = ResumeInterviewPredictionService(
    analysis_provider=resume_analysis_provider,
    prediction_provider=resume_prediction_provider,
    fallback_question_bank=InterviewPredictionFallbackQuestionBank(),
)
resume_editor_graph = None
resume_editor_graph_error: str | None = None
try:
    if dual_agent_client is None:
        raise RuntimeError("OpenAI 客户端初始化失败，请检查 API Key / Base URL 配置。")
    resume_editor_graph = build_resume_editor_graph(
        llm_client=dual_agent_client,
        model_name=DUAL_AGENT_MODEL,
        max_tokens=settings.resume_agent_max_tokens,
    )
except Exception as exc:
    resume_editor_graph = None
    resume_editor_graph_error = str(exc)
interview_graph = build_graph(llm_generate, settings)
ROLE_FALLBACK = "java_backend"
MIN_SESSION_MAX_TURNS = 1
MAX_SESSION_MAX_TURNS = 12
DEFAULT_SESSION_MAX_TURNS = max(MIN_SESSION_MAX_TURNS, settings.max_turns)
ASR_FILLER_TOKENS = (
    "那个",
    "就是",
    "然后",
    "嗯",
    "啊",
    "额",
    "呃",
    "哦",
    "诶",
    "欸",
    "唉",
    "喂",
    "哈喽",
    "hello",
    "hi",
)

def _normalize_max_turns(value: Any, default: int = DEFAULT_SESSION_MAX_TURNS) -> int:
    try:
        candidate = int(value)
    except (TypeError, ValueError):
        candidate = default
    return max(MIN_SESSION_MAX_TURNS, min(MAX_SESSION_MAX_TURNS, candidate))


def _initial_state(
    role: str,
    input_mode: str,
    session_id: str = "",
    max_turns: int | None = None,
    opening_order: int = 0,
) -> InterviewState:
    return {
        "session_id": session_id,
        "opening_order": opening_order,
        "role": role,
        "input_mode": input_mode,
        "max_turns": _normalize_max_turns(max_turns),
        "resume_text": "",
        "chat_history": [],
        "history": [],
        "hard_score": 58.0,
        "soft_score": 76.0,
        "turn": 0,
        "last_user_text": "",
        "last_ai_text": "",
        "last_ai_source": "model",
        "current_question_id": "",
        "current_question": "",
        "current_standard_answer": "",
        "current_question_turns": 0,
        "latest_score": 0.0,
        "latest_evaluation_reason": "",
        "latest_thinking": [],
        "last_question_id": "",
        "asked_question_ids": [],
        "retrieved_ids": [],
        "metrics": {},
        "judge_notes": "",
        "followup_topic": "",
        "strengths": [],
        "weaknesses": [],
        "report": None,
    }


class SessionState:
    def __init__(self) -> None:
        self.audio_chunks: List[bytes] = []
        self.sample_rate = 16000
        self.channels = 1
        self.state: InterviewState = _initial_state(ROLE_FALLBACK, "text")
        self.processing_task: asyncio.Task | None = None
        self.tts_task: asyncio.Task | None = None
        self.last_metrics: Dict[str, Any] = {}
        self.input_mode = "text"
        self.session_id = ""
        self.report_saved = False
        self.reply_seq = 0
        self.active_reply_id = ""
        self.interrupted_reply_ids: set[str] = set()

    def reset(self, role: str, input_mode: str, max_turns: int | None = None) -> None:
        self.audio_chunks = []
        self.last_metrics = {}
        self.input_mode = input_mode
        self.report_saved = False
        self.reply_seq = 0
        self.active_reply_id = ""
        self.interrupted_reply_ids.clear()
        opening_order = storage.count_sessions(role)
        self.session_id = storage.create_session(role, input_mode)
        self.state = _initial_state(role, input_mode, self.session_id, max_turns, opening_order)

    def next_reply_id(self) -> str:
        self.reply_seq += 1
        self.active_reply_id = f"reply-{self.reply_seq}"
        self.interrupted_reply_ids.discard(self.active_reply_id)
        return self.active_reply_id

    def interrupt_active_reply(self) -> str:
        reply_id = self.active_reply_id
        if reply_id:
            self.interrupted_reply_ids.add(reply_id)
        return reply_id

    def is_reply_interrupted(self, reply_id: str) -> bool:
        return bool(reply_id) and reply_id in self.interrupted_reply_ids


async def send_event(ws: WebSocket, event: str, data: Dict[str, Any]) -> None:
    await ws.send_text(json.dumps({"event": event, "data": data}, ensure_ascii=False))


async def send_processing_state(ws: WebSocket, stage: str, active: bool) -> None:
    await send_event(ws, "processing_state", {"stage": stage, "active": active})


def _extract_stream_chunk_text(chunk: Any) -> str:
    content = getattr(chunk, "content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        return "".join(parts)
    return str(content or "")


def _extract_resume_from_graph_output(output: Any) -> Dict[str, Any] | None:
    if not isinstance(output, dict):
        return None
    resume_data = output.get("resume_data")
    if not isinstance(resume_data, dict):
        return None
    return ensure_resume_data(resume_data)


def _extract_messages_from_graph_output(output: Any) -> List[BaseMessage]:
    if not isinstance(output, dict):
        return []
    messages = output.get("messages")
    if not isinstance(messages, list):
        return []
    return [message for message in messages if isinstance(message, BaseMessage)]


def _resume_agent_message_text(message: BaseMessage) -> str:
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        return "\n".join(part.strip() for part in parts if str(part).strip()).strip()
    return str(content or "").strip()


def _compact_resume_agent_history(messages: List[BaseMessage], max_turns: int) -> List[BaseMessage]:
    compacted: List[BaseMessage] = []

    for message in messages:
        text = _resume_agent_message_text(message)
        if not text:
            continue
        if isinstance(message, HumanMessage):
            compacted.append(HumanMessage(content=text))
            continue
        if isinstance(message, AIMessage):
            compacted.append(AIMessage(content=text))

    if max_turns <= 0:
        return compacted

    return compacted[-max_turns * 2 :]


def _compact_resume_agent_target_jd(value: Any, max_chars: int = 1800) -> str:
    cleaned = str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not cleaned:
        return ""
    if len(cleaned) <= max_chars:
        return cleaned
    return f"{cleaned[:max_chars].rstrip()}\n...(JD 内容过长，已自动截断)"


def split_text(text: str) -> List[str]:
    parts = re.split(r"([。！？.!?])", text)
    chunks: List[str] = []
    buffer = ""
    for part in parts:
        if not part:
            continue
        buffer += part
        if part in {"。", "！", "？", ".", "!", "?"}:
            chunks.append(buffer.strip())
            buffer = ""
    if buffer.strip():
        chunks.append(buffer.strip())
    return chunks


def split_tts_text(text: str, max_chars: int = 70) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []

    coarse_segments = split_text(cleaned) or [cleaned]
    chunks: List[str] = []
    pause_marks = ("，", "、", ",", "；", ";", "：", ":", " ")

    for segment in coarse_segments:
        remaining = segment.strip()
        while len(remaining) > max_chars:
            split_at = max(remaining.rfind(mark, 0, max_chars + 1) for mark in pause_marks)
            if split_at < max_chars // 2:
                split_at = max_chars
            head = remaining[:split_at].strip()
            if head:
                chunks.append(head)
            remaining = remaining[split_at:].strip()
        if remaining:
            if chunks and len(chunks[-1]) + len(remaining) + 1 <= max_chars:
                chunks[-1] = f"{chunks[-1]} {remaining}".strip()
            else:
                chunks.append(remaining)

    return chunks


def _normalize_transcript_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _looks_like_filler(text: str) -> bool:
    simplified = re.sub(r"[\s，。！？、,.!?~～…-]+", "", text.lower())
    if not simplified:
        return True

    remaining = simplified
    for token in sorted(ASR_FILLER_TOKENS, key=len, reverse=True):
        remaining = remaining.replace(token, "")
    return not remaining


def _is_meaningful_asr_text(text: str, duration_ms: int) -> bool:
    normalized = _normalize_transcript_text(text)
    if not normalized:
        return False

    simplified = re.sub(r"[\s，。！？、,.!?~～…-]+", "", normalized)
    if not simplified:
        return False

    if _looks_like_filler(normalized):
        return False

    chinese_chars = re.findall(r"[\u4e00-\u9fff]", simplified)
    latin_or_digits = re.findall(r"[A-Za-z0-9]", simplified)
    if len(chinese_chars) >= 2 or len(latin_or_digits) >= 3:
        return True

    return duration_ms >= 900 and (len(chinese_chars) >= 1 or len(latin_or_digits) >= 2)


def _current_overall(state: InterviewState) -> float:
    return round(state.get("hard_score", 0.0) * 0.72 + state.get("soft_score", 0.0) * 0.28, 2)


async def _synthesize_realtime_tts(text: str) -> tuple[bytes, str, str]:
    """
    WebSocket 实时面试优先走本地 edge-tts，尽量缩短首包语音时间。
    如果本地 TTS 不可用，再回退到远端 Qwen TTS。
    """
    cleaned = text.strip()
    if not cleaned:
        raise SFError(message="TTS text is empty", status_code=400)

    tts_errors: List[str] = []

    if edge_tts is not None:
        voice = os.getenv("EDGE_TTS_VOICE", "zh-CN-XiaoxiaoNeural").strip() or "zh-CN-XiaoxiaoNeural"
        rate = os.getenv("EDGE_TTS_RATE", "+12%").strip() or "+12%"
        try:
            communicator = edge_tts.Communicate(text=cleaned, voice=voice, rate=rate)
            audio_buffer = bytearray()
            async for chunk in communicator.stream():
                if chunk.get("type") != "audio":
                    continue
                data = chunk.get("data")
                if isinstance(data, (bytes, bytearray)):
                    audio_buffer.extend(data)
            audio_bytes = bytes(audio_buffer)
            if not audio_bytes:
                raise SFError(message="edge-tts returned empty audio", status_code=502)
            return audio_bytes, "audio/mpeg", "edge_tts"
        except SFError as exc:
            tts_errors.append(exc.message)
        except Exception as exc:
            tts_errors.append(f"edge-tts synthesis failed: {exc}")

    if settings.tts_enabled and _audio_provider_ready():
        try:
            audio_bytes = await run_tts(
                audio_client,
                _audio_tts_model(),
                cleaned,
                voice=_audio_tts_voice(),
                language_type=_audio_tts_language_type(),
                provider=AUDIO_PROVIDER,
                speaker=settings.doubao_realtime_speaker if AUDIO_PROVIDER == "doubao" else None,
            )
            return audio_bytes, "audio/wav", _audio_provider_label()
        except SFError as exc:
            tts_errors.append(exc.message)
        except Exception as exc:
            tts_errors.append(f"{_audio_provider_label()} tts synthesis failed: {exc}")
    elif settings.tts_enabled and not _audio_provider_ready():
        tts_errors.append(f"{_audio_provider_label()} credentials missing for TTS")
    elif not settings.tts_enabled:
        tts_errors.append("TTS disabled")

    if tts_errors:
        raise SFError(message="; ".join(tts_errors), status_code=502)
    raise SFError(message="No realtime TTS provider available", status_code=503)


async def stream_tts_audio(ws: WebSocket, text: str, reply_id: str) -> None:
    if not text.strip():
        return
    segments = split_tts_text(text) or [text.strip()]
    total_segments = len(segments)
    for index, segment in enumerate(segments):
        audio_bytes, mime_type, provider = await _synthesize_realtime_tts(segment)
        audio_base64 = base64.b64encode(audio_bytes).decode("utf-8")
        await send_event(
            ws,
            "audio_stream",
            {
                "audio_base64": audio_base64,
                "mime": mime_type,
                "source": provider,
                "reply_id": reply_id,
                "segment_index": index,
                "segment_total": total_segments,
                "text": segment,
            },
        )


async def send_ai_reply(ws: WebSocket, session: SessionState, ai_text: str) -> None:
    source = session.state.get("last_ai_source", "model")
    clean_text = ai_text.strip()
    if not clean_text:
        return
    fragments = split_text(clean_text) or [clean_text]
    reply_id = session.next_reply_id()
    await send_event(ws, "assistant_reply_start", {"reply_id": reply_id, "source": source})

    if settings.tts_enabled:
        async def _run_tts(local_reply_id: str, reply_text: str) -> None:
            await send_processing_state(ws, "tts", True)
            try:
                if session.is_reply_interrupted(local_reply_id):
                    return
                await stream_tts_audio(ws, reply_text, local_reply_id)
            except asyncio.CancelledError:
                return
            except SFError as exc:
                await send_event(ws, "error", {"code": exc.status_code or 500, "message": exc.message})
            finally:
                if session.tts_task is asyncio.current_task():
                    session.tts_task = None
                await send_processing_state(ws, "tts", False)
                await send_event(
                    ws,
                    "assistant_audio_complete",
                    {
                        "reply_id": local_reply_id,
                        "cancelled": session.is_reply_interrupted(local_reply_id),
                    },
                )

        session.tts_task = asyncio.create_task(_run_tts(reply_id, clean_text))
    else:
        await send_event(ws, "assistant_audio_complete", {"reply_id": reply_id, "cancelled": False})

    for fragment in fragments:
        if session.is_reply_interrupted(reply_id):
            return
        await send_event(
            ws,
            "ai_text",
            {"text_fragment": fragment, "is_final": False, "source": source, "reply_id": reply_id},
        )
        await asyncio.sleep(0.05)
    if session.is_reply_interrupted(reply_id):
        return
    await send_event(
        ws,
        "ai_text",
        {"text_fragment": clean_text, "is_final": True, "source": source, "reply_id": reply_id},
    )
    await send_event(ws, "assistant_reply_complete", {"reply_id": reply_id})


async def send_history_summary(ws: WebSocket, role: str) -> None:
    await send_event(
        ws,
        "history_summary",
        {
            "sessions": storage.list_history(role=role, limit=8),
            "growth_curve": storage.growth_curve(role=role, limit=8),
        },
    )


def _persist_assistant_turn(session: SessionState) -> None:
    if not session.session_id:
        return
    storage.add_turn(
        session.session_id,
        session.state.get("turn", 0),
        "assistant",
        session.state.get("last_ai_text", ""),
        session.state.get("last_ai_source", "model"),
    )


def _persist_user_turn(session: SessionState, text: str) -> None:
    if not session.session_id:
        return
    storage.add_turn(
        session.session_id,
        session.state.get("turn", 0) + 1,
        "user",
        text,
        session.input_mode,
    )


def _save_report_once(session: SessionState) -> None:
    if session.report_saved or not session.session_id or not session.state.get("report"):
        return
    storage.save_report(session.session_id, session.state.get("role", ROLE_FALLBACK), session.state["report"])
    session.report_saved = True


class StartInterviewRequest(BaseModel):
    """启动面试接口请求体。当前 role 仅作为预留字段。"""

    role: str | None = Field(default=None, description="岗位分类，可选")

    @field_validator("role")
    @classmethod
    def normalize_role(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class StartInterviewResponse(BaseModel):
    current_node_id: str
    concept_name: str
    ai_message: str
    system_action: str


class InterviewChatRequest(BaseModel):
    user_answer: str = Field(..., description="候选人的回答文本")
    current_node_id: str = Field(..., description="当前图谱节点 ID")

    @field_validator("user_answer", "current_node_id")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("字段不能为空")
        return cleaned


class InterviewChatResponse(BaseModel):
    score: int
    evaluation_reason: str
    action_taken: str
    next_node_id: str
    concept_name: str
    ai_message: str


class VoiceChatResponse(BaseModel):
    user_text: str
    score: int
    evaluation_reason: str
    action_taken: str
    next_node_id: str
    concept_name: str
    ai_message: str
    audio_base64: str
    audio_mime: str


class ResumeContextCreateRequest(BaseModel):
    text: str = Field(..., description="本场面试使用的简历纯文本")
    name: str | None = Field(default=None, description="简历显示名称")
    source: str | None = Field(default=None, description="简历来源，例如 generated / upload")

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        cleaned = str(value or "").strip()
        if not cleaned:
            raise ValueError("简历内容不能为空")
        return cleaned[:12000]

    @field_validator("name", "source")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class ResumeContextResponse(BaseModel):
    context_id: str
    name: str
    source: str
    preview: str
    expires_at: str


class ResumeAgentChatRequest(BaseModel):
    user_text: str = Field(..., description="用户当前这轮输入的口语化描述")
    draft_resume: Dict[str, Any] | None = Field(default=None, description="兼容旧版的简历 JSON")
    resume_context: Dict[str, Any] | None = Field(default=None, description="兼容旧版的简历上下文 JSON")
    confirmed_resume: Dict[str, Any] | None = Field(default=None, description="用户已确认的正式简历")
    candidate_resume: Dict[str, Any] | None = Field(default=None, description="AI 候选简历")
    preview_resume_source: str = Field(default="confirmed", description="右侧当前预览来源 confirmed / candidate")
    target_jd: str | None = Field(default=None, description="当前绑定的 JD 文本")
    history: List[Dict[str, str]] = Field(default_factory=list, description="最近的聊天记录")
    polish_request: Dict[str, Any] | None = Field(default=None, description="润色请求")

    @field_validator("user_text")
    @classmethod
    def validate_user_text(cls, value: str) -> str:
        cleaned = str(value or "").strip()
        if not cleaned:
            raise ValueError("用户输入不能为空")
        return cleaned[:2000]


class ResumeAgentChatResponse(BaseModel):
    assistant_message: str
    candidate_resume: Dict[str, Any] | None = None
    confirmed_resume: Dict[str, Any] = Field(default_factory=dict)
    candidate_patch: Dict[str, Any] = Field(default_factory=lambda: {"operations": []})
    candidate_updated: bool = False
    preview_resume_source: str = "confirmed"
    pending_questions: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    changed_sections: List[str] = Field(default_factory=list)
    extraction: Dict[str, Any] | None = None
    resume_json: Dict[str, Any] = Field(default_factory=dict)
    resume_updated: bool = False
    applied_tools: List[str] = Field(default_factory=list)
    source: str
    mode: str = "extraction"
    polish_candidate: Dict[str, Any] | None = None
    warning: str | None = None


class ResumePolishApplyRequest(BaseModel):
    confirmed_resume: Dict[str, Any] | None = Field(default=None, description="当前已确认简历")
    polish_candidate: Dict[str, Any] = Field(..., description="待应用的润色候选")
    accepted_field_paths: List[str] = Field(default_factory=list, description="用户接受的字段路径")


class ResumePolishApplyResponse(BaseModel):
    assistant_message: str
    confirmed_resume: Dict[str, Any] = Field(default_factory=dict)
    applied_patch: Dict[str, Any] = Field(default_factory=lambda: {"operations": []})
    applied_diffs: List[Dict[str, Any]] = Field(default_factory=list)
    changed_sections: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    source: str


class InterviewPredictionConfigPayload(BaseModel):
    targetRole: str = Field(default="后端开发", description="目标岗位")
    difficulty: str = Field(default="medium", description="难度 easy / medium / hard")
    questionCount: int = Field(default=15, description="题量")

    @field_validator("targetRole")
    @classmethod
    def validate_target_role(cls, value: str) -> str:
        cleaned = str(value or "").strip()
        return cleaned or "后端开发"

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value: str) -> str:
        cleaned = str(value or "").strip().lower()
        if cleaned not in {"easy", "medium", "hard"}:
            return "medium"
        return cleaned

    @field_validator("questionCount")
    @classmethod
    def validate_question_count(cls, value: int) -> int:
        try:
            normalized = int(value)
        except (TypeError, ValueError):
            normalized = 15
        return max(10, min(30, normalized))


class InterviewPredictionAnalyzeRequest(BaseModel):
    input: Dict[str, Any] = Field(..., description="统一后的 ResumeAnalysisInput")
    config: InterviewPredictionConfigPayload = Field(default_factory=InterviewPredictionConfigPayload)


class InterviewPredictionGenerateRequest(BaseModel):
    input: Dict[str, Any] = Field(..., description="统一后的 ResumeAnalysisInput")
    analysis: Dict[str, Any] = Field(..., description="第一阶段分析结果")
    config: InterviewPredictionConfigPayload = Field(default_factory=InterviewPredictionConfigPayload)


class InterviewPredictionRunRequest(BaseModel):
    input: Dict[str, Any] = Field(..., description="统一后的 ResumeAnalysisInput")
    config: InterviewPredictionConfigPayload = Field(default_factory=InterviewPredictionConfigPayload)


class InterviewPredictionUploadResponse(BaseModel):
    normalized_input: Dict[str, Any] = Field(default_factory=dict)


class InterviewPredictionAnalyzeResponse(BaseModel):
    normalized_input: Dict[str, Any] = Field(default_factory=dict)
    analysis: Dict[str, Any] = Field(default_factory=dict)


class InterviewPredictionGenerateResponse(BaseModel):
    session: Dict[str, Any] = Field(default_factory=dict)


def _require_ai_search_service() -> AISearchService:
    if ai_search_service is None:
        raise HTTPException(status_code=503, detail="ai search service is not initialized")
    return ai_search_service


def _serialize_ai_search_event(event: str, data: Dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _normalize_ai_search_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        **payload,
        "sections": payload.get("sections", []),
        "citations": payload.get("citations", []),
        "references": payload.get("references", []),
        "related_queries": payload.get("related_queries", []),
        "search_meta": payload.get("search_meta", {}),
    }


AI_SEARCH_WORKFLOW_LABELS = {
    "understand": "分析意图与拆解问题",
    "search": "调度 Tavily 执行全网检索",
    "materials": "整理学习资料与视频拓展",
    "answer": "交叉阅读并生成回答",
    "citations": "建立引用映射与交叉验证",
}
AI_SEARCH_ANSWER_CHUNK = 1


def _workflow_step_payload(key: str, state: str, tags: List[str], progress: int, detail: str = "") -> Dict[str, Any]:
    return {
        "key": key,
        "label": AI_SEARCH_WORKFLOW_LABELS.get(key, key),
        "state": state,
        "tags": tags,
        "progress": progress,
        "detail": detail,
    }


def _top_reference_tags(references: List[Dict[str, Any]]) -> List[str]:
    tags: List[str] = []
    for item in references:
        raw = str(item.get("source_group") or item.get("site_name") or "").strip().lower()
        if not raw:
            continue
        label = {
            "video": "视频",
            "official": "官方",
            "paper": "论文",
            "community": "社区",
            "web": "网页",
        }.get(raw, raw[:12])
        if label not in tags:
            tags.append(label)
        if len(tags) >= 3:
            break
    return tags


def _focus_terms(query: str, limit: int = 3) -> List[str]:
    normalized = re.sub(r"[^\w\u4e00-\u9fff]+", " ", str(query or "")).strip()
    if not normalized:
        return []
    chinese_terms = [item for item in re.findall(r"[\u4e00-\u9fff]{2,8}", normalized) if item not in {"帮我", "怎么", "一下", "以及", "一个", "什么", "问题"}]
    english_terms = [item for item in re.findall(r"[A-Za-z][A-Za-z0-9.+#-]{1,24}", normalized)]
    tags: List[str] = []
    for token in chinese_terms + english_terms:
        if token not in tags:
            tags.append(token)
        if len(tags) >= limit:
            break
    return tags


def _merge_reference_items(existing: List[Dict[str, Any]], incoming: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    merged = list(existing)
    seen = {str(item.get("id") or item.get("url") or "").strip().lower() for item in existing}
    for item in incoming:
        key = str(item.get("id") or item.get("url") or "").strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        merged.append(item)
    return merged


def _chunk_ai_search_text(text: str, chunk_size: int = AI_SEARCH_ANSWER_CHUNK) -> List[str]:
    normalized = text.replace("\r\n", "\n")
    if not normalized:
        return []
    chunks: List[str] = []
    cursor = 0
    punctuations = "\n，。！？；：,.!?;:"
    while cursor < len(normalized):
        window = normalized[cursor : cursor + chunk_size]
        if len(window) <= 1:
            chunks.append(window)
            break
        cut = max((window.rfind(token) for token in punctuations), default=-1)
        if cut >= max(2, chunk_size // 2):
            take = cut + 1
        else:
            take = len(window)
        chunks.append(window[:take])
        cursor += take
    return [item for item in chunks if item]


def _stream_ai_search_chunks(text: str) -> List[str]:
    normalized = text.replace("\r\n", "\n")
    if not normalized:
        return []
    chunk_size = 2 if re.search(r"[\u4e00-\u9fff]", normalized) else 6
    return _chunk_ai_search_text(normalized, chunk_size=chunk_size)


def _stream_llm_params_by_mode(mode: str) -> Dict[str, float | int]:
    if mode == "fast":
        return {"max_tokens": 720, "temperature": 0.52, "top_p": 0.9}
    if mode == "deep":
        return {"max_tokens": 2600, "temperature": 0.68, "top_p": 0.94}
    if mode == "interview":
        return {"max_tokens": 1600, "temperature": 0.62, "top_p": 0.93}
    return {"max_tokens": 1200, "temperature": 0.58, "top_p": 0.92}


def _minimum_answer_start_delay_ms(mode: str) -> int:
    if mode == "fast":
        return 1800
    if mode == "interview":
        return 7600
    if mode == "deep":
        return 10800
    return 4200


def _answer_section_title_by_mode(mode: str) -> str:
    return ""


def _answer_headline_by_mode(mode: str) -> str:
    return ""


def _answer_kicker_by_mode(mode: str) -> str:
    return ""



def _require_rest_agent() -> tuple[KnowledgeBase, AgenticInterviewService]:
    if question_bank_error:
        raise HTTPException(status_code=503, detail=f"question bank unavailable: {question_bank_error}")
    if rest_agent_error:
        raise HTTPException(status_code=503, detail=f"interview engine unavailable: {rest_agent_error}")
    if question_bank is None or rest_agent is None:
        raise HTTPException(status_code=503, detail="interview engine is not initialized")
    return question_bank, rest_agent


def _build_start_response() -> StartInterviewResponse:
    """生成 REST 开始面试时的首条消息。"""
    kb, agent = _require_rest_agent()
    role = ROLE_FALLBACK
    start_item = agent.opening_item(role, used_ids=[], selection_seed="rest-opening")
    if start_item is None:
        raise HTTPException(status_code=503, detail="no opening interview question available")
    opening = agent.build_rest_start_text(start_item["question"])
    return StartInterviewResponse(
        current_node_id=start_item["id"],
        concept_name=start_item["question"],
        ai_message=opening,
        system_action="START",
    )


def _infer_audio_mime_type(file_path: Path) -> str:
    """根据文件后缀推断音频 MIME，便于 ASR 上传时标注真实类型。"""
    suffix = file_path.suffix.lower()
    return {
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".m4a": "audio/mp4",
        ".aac": "audio/aac",
        ".ogg": "audio/ogg",
        ".webm": "audio/webm",
    }.get(suffix, "application/octet-stream")


async def asr_transcribe(file_path: Path) -> str:
    """
    语音识别函数桩。

    当前默认实现会根据环境自动选择音频引擎：
    1. 读取临时音频文件字节。
    2. 结合后缀推断 MIME。
    3. 调用项目内已有 run_asr / 音频客户端。

    后续如果要切百度、火山或本地 Whisper，只需要改这里。
    """
    if not settings.asr_enabled:
        raise HTTPException(status_code=503, detail="ASR disabled. Set ASR_ENABLED=true to enable voice input.")
    if not _audio_provider_ready():
        raise HTTPException(status_code=503, detail=f"{_audio_provider_label()} credentials missing for ASR.")

    audio_bytes = await asyncio.to_thread(file_path.read_bytes)
    mime_type = _infer_audio_mime_type(file_path)
    return await run_asr(
        audio_client,
        _audio_asr_model(),
        audio_bytes,
        settings.qwen_asr_language,
        mime_type=mime_type,
        provider=AUDIO_PROVIDER,
    )


async def tts_synthesize(text: str) -> tuple[bytes, str]:
    """
    语音合成函数桩。

    策略：
    1. 如果配置了项目音频服务，优先走项目内已有 TTS。
    2. 否则尝试走 edge-tts 作为轻量级免费兜底。
    3. 两者都不可用时返回 503。
    """
    cleaned = text.strip()
    if not cleaned:
        raise HTTPException(status_code=400, detail="TTS text is empty.")

    if settings.tts_enabled and _audio_provider_ready():
        audio_bytes = await run_tts(
            audio_client,
            _audio_tts_model(),
            cleaned,
            voice=_audio_tts_voice(),
            language_type=_audio_tts_language_type(),
            provider=AUDIO_PROVIDER,
            speaker=settings.doubao_realtime_speaker if AUDIO_PROVIDER == "doubao" else None,
        )
        return audio_bytes, "audio/wav"

    if edge_tts is not None:
        voice = os.getenv("EDGE_TTS_VOICE", "zh-CN-XiaoxiaoNeural").strip() or "zh-CN-XiaoxiaoNeural"
        try:
            communicator = edge_tts.Communicate(text=cleaned, voice=voice)
            audio_buffer = bytearray()
            async for chunk in communicator.stream():
                if chunk.get("type") != "audio":
                    continue
                data = chunk.get("data")
                if isinstance(data, (bytes, bytearray)):
                    audio_buffer.extend(data)
            audio_bytes = bytes(audio_buffer)
            if not audio_bytes:
                raise HTTPException(status_code=502, detail="edge-tts returned empty audio.")
            return audio_bytes, "audio/mpeg"
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"edge-tts synthesis failed: {exc}") from exc

    raise HTTPException(
        status_code=503,
        detail="No TTS provider available. Enable Qwen TTS or install edge-tts.",
    )


async def _run_interview_turn(current_node_id: str, user_text: str) -> InterviewChatResponse:
    """REST 兼容接口：单轮 stateless 评估并给出下一题。"""
    kb, agent = _require_rest_agent()
    current_item = kb.find_item(current_node_id)
    if current_item is None:
        raise HTTPException(status_code=404, detail=f"current node not found: {current_node_id}")

    evaluation = await agent.evaluate_answer_detail(
        question=str(current_item.get("question", "")).strip(),
        standard_answer=str(current_item.get("excellent_answer", "")).strip(),
        user_answer=user_text,
        item=current_item,
    )
    score = int(evaluation["score"])
    weak_feedback = score < 60

    next_item = agent.next_item(
        role=str(current_item.get("role", ROLE_FALLBACK)),
        used_ids=[current_item["id"]],
        current_question_id=current_item["id"],
        user_text=user_text,
        selection_seed=f"rest-{current_item['id']}-{score}",
    )

    if next_item is None:
        return InterviewChatResponse(
            score=score,
            evaluation_reason=str(evaluation["reason"]),
            action_taken="END",
            next_node_id=current_item["id"],
            concept_name=str(current_item.get("question", "")),
            ai_message="这个方向我先问到这里，后面我们再换别的模块继续。",
        )

    ai_message = agent.build_transition_text(next_item["question"], weak_feedback=weak_feedback)
    return InterviewChatResponse(
        score=score,
        evaluation_reason=str(evaluation["reason"]),
        action_taken="NEXT_QUESTION" if weak_feedback or score >= 75 else "CONTINUE",
        next_node_id=next_item["id"],
        concept_name=next_item["question"],
        ai_message=ai_message,
    )


@app.on_event("startup")
async def startup_event() -> None:
    return None


@app.get("/health")
async def health() -> Dict[str, Any]:
    if edge_tts is not None and settings.tts_enabled and _audio_provider_ready():
        realtime_tts_provider = f"edge_tts_with_{_audio_provider_label()}_fallback"
    elif edge_tts is not None:
        realtime_tts_provider = "edge_tts"
    elif settings.tts_enabled and _audio_provider_ready():
        realtime_tts_provider = _audio_provider_label()
    else:
        realtime_tts_provider = "disabled"
    question_bank_stats = question_bank.stats() if question_bank is not None else {}
    return {
        "status": "ok",
        "llm_provider": "openai_compatible_agent",
        "asr_provider": "disabled" if not settings.asr_enabled else _audio_provider_label(),
        "tts_provider": realtime_tts_provider,
        "sf_api_configured": bool(settings.sf_api_key),
        "sf_llm_model_configured": bool(settings.sf_llm_model),
        "qwen_audio_api_configured": bool(settings.qwen_audio_api_key),
        "doubao_realtime_configured": _doubao_audio_available(),
        "question_bank_ready": question_bank_error is None and question_bank is not None,
        "question_bank_source": question_bank.source_name if question_bank is not None else None,
        "question_bank_path": question_bank.source_path if question_bank is not None else None,
        "question_bank_items": len(question_bank.items) if question_bank is not None else 0,
        "question_bank_retrieval_mode": question_bank_stats.get("retrieval_mode"),
        "question_bank_vector_ready": question_bank_stats.get("vector_ready"),
        "question_bank_vector_error": question_bank_stats.get("vector_error"),
        "question_bank_vector_last_error": question_bank_stats.get("vector_last_error"),
        "question_bank_role_counts": question_bank_stats.get("role_counts", {}),
        "interview_engine_ready": rest_agent_error is None and rest_agent is not None,
        "interview_engine_error": rest_agent_error or question_bank_error,
        "dual_agent_ready": dual_agent_client is not None and not bool(_dual_agent_config_error()),
        "dual_agent_model": DUAL_AGENT_MODEL or None,
        "dual_agent_base_url": DUAL_AGENT_BASE_URL or None,
        "dual_agent_memory_messages": len(short_term_memory),
        "dual_agent_next_strategy": global_profile.next_strategy,
    }


@app.post("/api/chat", response_model=DualAgentChatResponse)
async def api_dual_agent_chat(
    payload: DualAgentChatRequest,
    background_tasks: BackgroundTasks,
) -> DualAgentChatResponse:
    """
    主面试官接口：
    1. 读取档案快照 + 最近 3 轮短期记忆；
    2. 极速生成下一句追问；
    3. 更新短期记忆窗口；
    4. 把上一轮 Q&A 丢给 Shadow Agent 异步更新档案；
    5. 立即把追问返回给前端。
    """

    global latest_interviewer_question

    candidate_answer = payload.candidate_answer

    async with dual_agent_state_lock:
        profile_snapshot = global_profile.model_copy(deep=True)
        memory_snapshot = [dict(item) for item in short_term_memory]
        previous_question = latest_interviewer_question.strip()

    try:
        interviewer_question = await _call_dual_agent_llm(
            _build_main_agent_messages(
                candidate_answer=candidate_answer,
                profile_snapshot=profile_snapshot,
                memory_snapshot=memory_snapshot,
            ),
            temperature=0.65,
            max_tokens=220,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except (APITimeoutError, APIConnectionError) as exc:
        raise HTTPException(status_code=504, detail=f"主面试官调用超时或网络失败：{exc}") from exc
    except APIStatusError as exc:
        raise HTTPException(status_code=502, detail=f"主面试官模型服务异常：{exc}") from exc
    except Exception as exc:
        logger.exception("主面试官生成问题失败")
        raise HTTPException(status_code=500, detail=f"主面试官生成问题失败：{exc}") from exc

    cleaned_question = " ".join(str(interviewer_question or "").split()).strip()
    if not cleaned_question:
        raise HTTPException(status_code=502, detail="主面试官返回了空问题，请稍后重试。")

    async with dual_agent_state_lock:
        if candidate_answer:
            short_term_memory.append({"role": "user", "content": candidate_answer})
        short_term_memory.append({"role": "assistant", "content": cleaned_question})
        while len(short_term_memory) > SHORT_TERM_MEMORY_LIMIT:
            short_term_memory.pop(0)
        latest_interviewer_question = cleaned_question
        memory_message_count = len(short_term_memory)

    profile_update_scheduled = bool(candidate_answer and previous_question)
    if profile_update_scheduled:
        background_tasks.add_task(update_profile_background, previous_question, candidate_answer)

    return DualAgentChatResponse(
        interviewer_question=cleaned_question,
        profile_update_scheduled=profile_update_scheduled,
        memory_message_count=memory_message_count,
    )


@app.get("/api/profile", response_model=CandidateProfile)
async def api_dual_agent_profile() -> CandidateProfile:
    """
    调试辅助接口：直接查看 Shadow Agent 在后台维护的候选人草稿本。
    """

    async with dual_agent_state_lock:
        return global_profile.model_copy(deep=True)


def _normalize_uploaded_document_text(text: str, max_length: int = 16000) -> str:
    cleaned = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    if not cleaned:
        return ""
    return cleaned[:max_length]


def _decode_uploaded_text(raw_bytes: bytes) -> str:
    last_error: Exception | None = None
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return raw_bytes.decode(encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
    raise ValueError(f"Unable to decode text file: {last_error}") from last_error


def _extract_docx_text(raw_bytes: bytes) -> str:
    try:
        archive = zipfile.ZipFile(io.BytesIO(raw_bytes))
    except zipfile.BadZipFile as exc:
        raise ValueError("Uploaded DOCX is not a valid zip package.") from exc

    xml_names = [
        "word/document.xml",
        *sorted(name for name in archive.namelist() if re.fullmatch(r"word/header\d+\.xml", name)),
        *sorted(name for name in archive.namelist() if re.fullmatch(r"word/footer\d+\.xml", name)),
        *sorted(name for name in archive.namelist() if re.fullmatch(r"word/footnotes\.xml", name)),
        *sorted(name for name in archive.namelist() if re.fullmatch(r"word/endnotes\.xml", name)),
    ]

    text_parts: List[str] = []
    for name in xml_names:
        if name not in archive.namelist():
            continue
        try:
            root = ElementTree.fromstring(archive.read(name))
        except ElementTree.ParseError:
            continue

        for element in root.iter():
            local_name = element.tag.rsplit("}", 1)[-1]
            if local_name == "t" and element.text:
                text_parts.append(element.text)
            elif local_name in {"tab"}:
                text_parts.append("\t")
            elif local_name in {"br", "cr"}:
                text_parts.append("\n")
            elif local_name == "p":
                text_parts.append("\n")

        text_parts.append("\n")

    parsed_text = "".join(text_parts)
    if not parsed_text.strip():
        raise ValueError("DOCX parser did not find readable text in word/document.xml.")
    return parsed_text


@app.post("/api/resume/parse")
async def api_resume_parse(file: UploadFile = File(...)) -> Dict[str, Any]:
    file_name = getattr(file, "filename", "") or "resume"
    suffix = Path(file_name).suffix.lower()
    raw_bytes = await file.read()

    if not raw_bytes:
        raise HTTPException(status_code=400, detail=f"Uploaded file '{file_name}' is empty.")

    try:
        if suffix in {".txt", ".md"}:
            parsed_text = _decode_uploaded_text(raw_bytes)
        elif suffix == ".docx":
            parsed_text = _extract_docx_text(raw_bytes)
        else:
            raise HTTPException(
                status_code=415,
                detail=(
                    f"Resume parser does not support '{file_name}' yet. "
                    "Currently supported formats are TXT, MD, and DOCX."
                ),
            )
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to parse '{file_name}': {exc}") from exc

    normalized_text = _normalize_uploaded_document_text(parsed_text)
    if not normalized_text:
        raise HTTPException(status_code=422, detail=f"Parser could not extract readable text from '{file_name}'.")

    return {
        "name": file_name,
        "text": normalized_text,
        "content": normalized_text,
        "source": "backend_parser",
    }


@app.post("/api/interview-prediction/upload", response_model=InterviewPredictionUploadResponse)
async def api_interview_prediction_upload(
    request: Request,
    file: UploadFile = File(...),
) -> InterviewPredictionUploadResponse:
    request_id = uuid.uuid4().hex[:8]
    debug_enabled = _interview_prediction_debug_enabled(request)
    file_name = getattr(file, "filename", "") or "resume"
    raw_bytes = await file.read()
    _interview_prediction_debug_log(
        request_id,
        debug_enabled,
        "upload.received",
        filename=file_name,
        contentType=getattr(file, "content_type", "") or "",
        byteSize=len(raw_bytes),
        ocrProvider=settings.resume_ocr_provider,
        ocrModel=settings.resume_ocr_model,
    )

    try:
        normalized_input = await build_resume_analysis_input_from_upload(
            file_name=file_name,
            content_type=getattr(file, "content_type", "") or "",
            file_bytes=raw_bytes,
            ocr_provider=resume_ocr_provider,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except APITimeoutError as exc:
        logger.warning("Interview prediction OCR timed out request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=504, detail="读取本地简历超时，请稍后重试。") from exc
    except APIConnectionError as exc:
        logger.warning("Interview prediction OCR connection error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail="OCR 服务连接失败，请检查网络或 provider 配置。") from exc
    except APIStatusError as exc:
        logger.warning("Interview prediction OCR upstream status error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail=f"OCR 服务返回异常：{exc}") from exc
    except RuntimeError as exc:
        logger.warning("Interview prediction upload runtime error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Interview prediction upload unexpected error request_id=%s", request_id)
        raise HTTPException(status_code=500, detail=f"本地简历读取接口内部异常：{type(exc).__name__}") from exc

    _interview_prediction_debug_log(
        request_id,
        debug_enabled,
        "upload.completed",
        source=normalized_input.get("source", ""),
        resumeTitle=normalized_input.get("resumeTitle", ""),
        textLength=len(str(normalized_input.get("rawText", "") or "")),
        pages=normalized_input.get("metadata", {}).get("pages", None) if isinstance(normalized_input.get("metadata"), dict) else None,
        hasEmptyText=not bool(str(normalized_input.get("rawText", "") or "").strip()),
    )

    return InterviewPredictionUploadResponse(normalized_input=dict(normalized_input))


@app.post("/api/interview-prediction/analyze", response_model=InterviewPredictionAnalyzeResponse)
async def api_interview_prediction_analyze(
    request: Request,
    payload: InterviewPredictionAnalyzeRequest,
) -> InterviewPredictionAnalyzeResponse:
    request_id = uuid.uuid4().hex[:8]
    debug_enabled = _interview_prediction_debug_enabled(request)
    try:
        normalized_input = normalize_resume_analysis_input(payload.input)
        normalized_config = normalize_prediction_config(payload.config.model_dump())
        _interview_prediction_debug_log(
            request_id,
            debug_enabled,
            "analyze.received",
            source=normalized_input.get("source", ""),
            resumeId=normalized_input.get("resumeId", ""),
            hasJD=bool(str(normalized_input.get("jobDescription", "") or "").strip()),
            rawTextLength=len(str(normalized_input.get("rawText", "") or "")),
            analysisModel=settings.resume_analysis_model,
            analysisTimeoutSeconds=INTERVIEW_PREDICTION_ANALYSIS_TIMEOUT_SECONDS,
            targetRole=normalized_config.get("targetRole", ""),
        )
        analysis = await resume_interview_prediction_service.analyze_resume(normalized_input, normalized_config)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except APITimeoutError as exc:
        logger.warning("Interview prediction analyze timed out request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=504, detail="简历分析超时，请稍后重试。") from exc
    except APIConnectionError as exc:
        logger.warning("Interview prediction analyze connection error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail="简历分析服务连接失败，请检查模型配置。") from exc
    except APIStatusError as exc:
        logger.warning("Interview prediction analyze upstream status error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail=f"简历分析服务返回异常：{exc}") from exc
    except RuntimeError as exc:
        logger.warning("Interview prediction analyze runtime error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Interview prediction analyze unexpected error request_id=%s", request_id)
        raise HTTPException(status_code=500, detail=f"简历分析接口内部异常：{type(exc).__name__}") from exc

    _interview_prediction_debug_log(
        request_id,
        debug_enabled,
        "analyze.completed",
        hasProfileSummary=bool(str(analysis.get("profileSummary", "") or "").strip()),
        strengthsCount=len(analysis.get("strengths", []) or []),
        risksCount=len(analysis.get("risks", []) or []),
        coreTechStackCount=len(analysis.get("coreTechStack", []) or []),
    )

    return InterviewPredictionAnalyzeResponse(
        normalized_input=dict(normalized_input),
        analysis=dict(analysis),
    )


@app.post("/api/interview-prediction/generate", response_model=InterviewPredictionGenerateResponse)
async def api_interview_prediction_generate(
    request: Request,
    payload: InterviewPredictionGenerateRequest,
) -> InterviewPredictionGenerateResponse:
    request_id = uuid.uuid4().hex[:8]
    debug_enabled = _interview_prediction_debug_enabled(request)
    try:
        normalized_input = normalize_resume_analysis_input(payload.input)
        normalized_config = normalize_prediction_config(payload.config.model_dump())
        _interview_prediction_debug_log(
            request_id,
            debug_enabled,
            "generate.received",
            source=normalized_input.get("source", ""),
            resumeId=normalized_input.get("resumeId", ""),
            hasJD=bool(str(normalized_input.get("jobDescription", "") or "").strip()),
            rawTextLength=len(str(normalized_input.get("rawText", "") or "")),
            analysisHasProfileSummary=bool(str(payload.analysis.get("profileSummary", "") or "").strip()),
            analysisStrengthCount=len(payload.analysis.get("strengths", []) or []),
            predictionModel=settings.resume_prediction_model,
            predictionTimeoutSeconds=INTERVIEW_PREDICTION_GENERATION_TIMEOUT_SECONDS,
            requestedQuestionCount=normalized_config.get("questionCount", 0),
        )
        session = await resume_interview_prediction_service.generate_questions(
            normalized_input,
            payload.analysis,
            normalized_config,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except APITimeoutError as exc:
        logger.warning("Interview prediction generate timed out request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=504, detail="押题生成超时，请稍后重试。") from exc
    except APIConnectionError as exc:
        logger.warning("Interview prediction generate connection error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail="押题生成服务连接失败，请检查模型配置。") from exc
    except APIStatusError as exc:
        logger.warning("Interview prediction generate upstream status error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail=f"押题生成服务返回异常：{exc}") from exc
    except RuntimeError as exc:
        logger.warning("Interview prediction generate runtime error request_id=%s error=%s", request_id, exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Interview prediction generate unexpected error request_id=%s", request_id)
        raise HTTPException(status_code=500, detail=f"押题生成接口内部异常：{type(exc).__name__}") from exc

    _interview_prediction_debug_log(
        request_id,
        debug_enabled,
        "generate.completed",
        sessionId=session.get("id", ""),
        questionCount=len(session.get("questions", []) or []),
        createdAt=session.get("createdAt", ""),
    )

    return InterviewPredictionGenerateResponse(session=dict(session))


@app.post("/api/interview-prediction/run", response_model=InterviewPredictionGenerateResponse)
async def api_interview_prediction_run(
    payload: InterviewPredictionRunRequest,
) -> InterviewPredictionGenerateResponse:
    try:
        normalized_input = normalize_resume_analysis_input(payload.input)
        normalized_config = normalize_prediction_config(payload.config.model_dump())
        session = await resume_interview_prediction_service.run_prediction(normalized_input, normalized_config)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except APITimeoutError as exc:
        logger.warning("Interview prediction run timed out: %s", exc)
        raise HTTPException(status_code=504, detail="智能押题超时，请稍后重试。") from exc
    except APIConnectionError as exc:
        logger.warning("Interview prediction run connection error: %s", exc)
        raise HTTPException(status_code=502, detail="智能押题服务连接失败，请检查模型配置。") from exc
    except APIStatusError as exc:
        logger.warning("Interview prediction run upstream status error: %s", exc)
        raise HTTPException(status_code=502, detail=f"智能押题服务返回异常：{exc}") from exc
    except RuntimeError as exc:
        logger.warning("Interview prediction run runtime error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Interview prediction run unexpected error")
        raise HTTPException(status_code=500, detail=f"智能押题接口内部异常：{type(exc).__name__}") from exc

    return InterviewPredictionGenerateResponse(session=dict(session))


@app.post("/api/resume-agent/chat", response_model=ResumeAgentChatResponse)
async def api_resume_agent_chat(payload: ResumeAgentChatRequest) -> ResumeAgentChatResponse:
    try:
        normalized_confirmed = payload.confirmed_resume or payload.resume_context or payload.draft_resume
        auto_polish_request = payload.polish_request
        if auto_polish_request is None:
            detected = detect_polish_request(
                payload.user_text,
                resume_agent.normalize_document(payload.candidate_resume or normalized_confirmed),
            )
            auto_polish_request = detected

        if auto_polish_request:
            result = await resume_polish_service.handle_request(
                user_text=payload.user_text,
                confirmed_resume=normalized_confirmed,
                candidate_resume=payload.candidate_resume,
                preview_resume_source=str(payload.preview_resume_source or "confirmed"),
                target_jd=str(payload.target_jd or ""),
                history=payload.history,
                polish_request=auto_polish_request,
            )
        else:
            result = await resume_agent.handle_turn(
                user_text=payload.user_text,
                confirmed_resume=normalized_confirmed,
                candidate_resume=payload.candidate_resume,
                preview_resume_source=str(payload.preview_resume_source or "confirmed"),
                target_jd=str(payload.target_jd or ""),
                draft_resume=payload.draft_resume,
                resume_context=payload.resume_context,
                history=payload.history,
            )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except APITimeoutError as exc:
        logger.warning("Resume agent timed out: %s", exc)
        raise HTTPException(status_code=504, detail="简历服务超时，请稍后重试。") from exc
    except APIConnectionError as exc:
        logger.warning("Resume agent connection error: %s", exc)
        raise HTTPException(status_code=502, detail="简历服务连接失败，请检查网络或模型服务配置。") from exc
    except APIStatusError as exc:
        logger.warning("Resume agent upstream status error: %s", exc)
        raise HTTPException(status_code=502, detail=f"简历服务返回异常：{exc}") from exc
    except RuntimeError as exc:
        logger.warning("Resume agent runtime error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Resume agent unexpected error")
        raise HTTPException(status_code=500, detail=f"简历抽取接口内部异常：{type(exc).__name__}") from exc

    return ResumeAgentChatResponse(
        assistant_message=str(result.get("assistant_message", "")).strip(),
        candidate_resume=dict(result.get("candidate_resume", {}) or {}) if isinstance(result.get("candidate_resume"), dict) else None,
        confirmed_resume=dict(result.get("confirmed_resume", {}) or {}),
        candidate_patch=dict(result.get("candidate_patch", {}) or {"operations": []}),
        candidate_updated=bool(result.get("candidate_updated")),
        preview_resume_source=str(result.get("preview_resume_source", "confirmed") or "confirmed"),
        pending_questions=[str(item).strip() for item in result.get("pending_questions", []) if str(item).strip()],
        warnings=[str(item).strip() for item in result.get("warnings", []) if str(item).strip()],
        changed_sections=[str(item).strip() for item in result.get("changed_sections", []) if str(item).strip()],
        extraction=dict(result.get("extraction", {}) or {}) if isinstance(result.get("extraction"), dict) else None,
        resume_json=dict(result.get("resume_json", {}) or {}),
        resume_updated=bool(result.get("resume_updated")),
        applied_tools=[str(item).strip() for item in result.get("applied_tools", []) if str(item).strip()],
        source=str(result.get("source", "heuristic")).strip() or "heuristic",
        mode=str(result.get("mode", "extraction") or "extraction"),
        polish_candidate=dict(result.get("polish_candidate", {}) or {}) if isinstance(result.get("polish_candidate"), dict) else None,
        warning=str(result.get("warning")).strip() if result.get("warning") else None,
    )


def _format_resume_agent_sse(event: str, payload: Dict[str, Any]) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False, default=str)}\n\n"


def _stream_resume_agent_result_events(result: Dict[str, Any]) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    candidate_patch = result.get("candidate_patch", {}) or {}
    operations = candidate_patch.get("operations", []) if isinstance(candidate_patch, dict) else []

    for operation in operations:
        if not isinstance(operation, dict) or operation.get("op") != "replace":
            continue
        section = str(operation.get("section", "")).strip()
        value = operation.get("value")
        if not section:
            continue

        if section == "personalInfo" and isinstance(value, dict):
            for field, field_value in value.items():
                events.append(
                    {
                        "type": "field_patch",
                        "payload": {
                            "module": "personalInfo",
                            "field": str(field),
                            "value": field_value,
                        },
                    }
                )
            continue

        item_index: int | None = None
        if isinstance(value, list) and value:
            item_index = len(value) - 1
        events.append(
            {
                "type": "section_patch",
                "payload": {
                    "module": section,
                    "value": value,
                    "itemIndex": item_index,
                },
            }
        )

    assistant_message = str(result.get("assistant_message", "")).strip()
    if assistant_message:
        for chunk in re.findall(r".{1,14}(?:\s+|$)", assistant_message, flags=re.DOTALL):
            cleaned_chunk = chunk
            if cleaned_chunk:
                events.append({"type": "text_delta", "payload": {"text": cleaned_chunk}})

    events.append(
        {
            "type": "done",
            "payload": {
                "finalText": assistant_message,
                "finalCandidate": result.get("candidate_resume"),
                "response": result,
            },
        }
    )
    return events


@app.post("/api/resume-agent/chat/stream")
async def api_resume_agent_chat_stream(payload: ResumeAgentChatRequest) -> StreamingResponse:
    async def event_stream() -> AsyncIterator[str]:
        try:
            normalized_confirmed = payload.confirmed_resume or payload.resume_context or payload.draft_resume
            auto_polish_request = payload.polish_request
            if auto_polish_request is None:
                detected = detect_polish_request(
                    payload.user_text,
                    resume_agent.normalize_document(payload.candidate_resume or normalized_confirmed),
                )
                auto_polish_request = detected

            if auto_polish_request:
                yield _format_resume_agent_sse("status", {"phase": "started", "message": "已开始生成润色候选。"})
                yield _format_resume_agent_sse("text_delta", {"text": "我正在整理这轮润色候选，并准备可确认的 diff。\n\n"})
                result = await resume_polish_service.handle_request(
                    user_text=payload.user_text,
                    confirmed_resume=normalized_confirmed,
                    candidate_resume=payload.candidate_resume,
                    preview_resume_source=str(payload.preview_resume_source or "confirmed"),
                    target_jd=str(payload.target_jd or ""),
                    history=payload.history,
                    polish_request=auto_polish_request,
                )
                yield _format_resume_agent_sse("status", {"phase": "patching", "message": "正在同步润色候选预览。"})
                for event in _stream_resume_agent_result_events(result):
                    yield _format_resume_agent_sse(str(event.get("type", "status")), dict(event.get("payload", {}) or {}))
            else:
                async for event in resume_agent.stream_turn(
                    user_text=payload.user_text,
                    confirmed_resume=normalized_confirmed,
                    candidate_resume=payload.candidate_resume,
                    preview_resume_source=str(payload.preview_resume_source or "confirmed"),
                    target_jd=str(payload.target_jd or ""),
                    draft_resume=payload.draft_resume,
                    resume_context=payload.resume_context,
                    history=payload.history,
                ):
                    yield _format_resume_agent_sse(str(event.get("type", "status")), dict(event.get("payload", {}) or {}))
        except ValueError as exc:
            yield _format_resume_agent_sse("error", {"message": str(exc), "phase": "failed"})
        except APITimeoutError as exc:
            logger.warning("Resume agent stream timed out: %s", exc)
            yield _format_resume_agent_sse("error", {"message": "简历流式服务超时，请稍后重试。", "phase": "failed"})
        except APIConnectionError as exc:
            logger.warning("Resume agent stream connection error: %s", exc)
            yield _format_resume_agent_sse("error", {"message": "简历流式服务连接失败，请检查网络或模型服务配置。", "phase": "failed"})
        except APIStatusError as exc:
            logger.warning("Resume agent stream upstream status error: %s", exc)
            yield _format_resume_agent_sse("error", {"message": f"简历流式服务返回异常：{exc}", "phase": "failed"})
        except RuntimeError as exc:
            logger.warning("Resume agent stream runtime error: %s", exc)
            yield _format_resume_agent_sse("error", {"message": str(exc), "phase": "failed"})
        except Exception as exc:
            logger.exception("Resume agent stream unexpected error")
            yield _format_resume_agent_sse("error", {"message": f"简历流式接口内部异常：{type(exc).__name__}", "phase": "failed"})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/resume-agent/polish/apply", response_model=ResumePolishApplyResponse)
async def api_resume_polish_apply(payload: ResumePolishApplyRequest) -> ResumePolishApplyResponse:
    try:
        result = resume_polish_service.apply_candidate(
            confirmed_resume=payload.confirmed_resume,
            polish_candidate=payload.polish_candidate,
            accepted_field_paths=payload.accepted_field_paths,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        logger.warning("Resume polish apply runtime error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Resume polish apply unexpected error")
        raise HTTPException(status_code=500, detail=f"简历润色确认接口内部异常：{type(exc).__name__}") from exc

    return ResumePolishApplyResponse(
        assistant_message=str(result.get("assistant_message", "")).strip(),
        confirmed_resume=dict(result.get("confirmed_resume", {}) or {}),
        applied_patch=dict(result.get("applied_patch", {}) or {"operations": []}),
        applied_diffs=[dict(item) for item in result.get("applied_diffs", []) if isinstance(item, dict)],
        changed_sections=[str(item).strip() for item in result.get("changed_sections", []) if str(item).strip()],
        warnings=[str(item).strip() for item in result.get("warnings", []) if str(item).strip()],
        source=str(result.get("source", "polish_apply")).strip() or "polish_apply",
    )


@app.post("/api/interview/resume-context", response_model=ResumeContextResponse)
async def api_create_resume_context(payload: ResumeContextCreateRequest) -> ResumeContextResponse:
    try:
        context_payload = resume_context_store.create(
            text=payload.text,
            name=payload.name or "",
            source=payload.source or "upload",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ResumeContextResponse(**context_payload)


@app.get("/api/interview/resume-context/{context_id}", response_model=ResumeContextResponse)
async def api_get_resume_context(context_id: str) -> ResumeContextResponse:
    context = resume_context_store.get(context_id)
    if context is None:
        raise HTTPException(status_code=404, detail="resume context not found or expired")
    return ResumeContextResponse(**context.to_public_dict())


@app.get("/api/interview/start", response_model=StartInterviewResponse)
async def api_interview_start_get() -> StartInterviewResponse:
    return _build_start_response()


@app.post("/api/interview/start", response_model=StartInterviewResponse)
async def api_interview_start_post(payload: StartInterviewRequest | None = None) -> StartInterviewResponse:
    _ = payload
    return _build_start_response()


@app.post("/api/interview/chat", response_model=InterviewChatResponse)
async def api_interview_chat(payload: InterviewChatRequest) -> InterviewChatResponse:
    return await _run_interview_turn(
        current_node_id=payload.current_node_id,
        user_text=payload.user_answer,
    )


@app.post("/api/interview/voice_chat", response_model=VoiceChatResponse)
async def api_interview_voice_chat(
    audio_file: UploadFile = File(..., description="前端上传的录音文件"),
    current_node_id: str = Form(..., description="当前图谱节点 ID"),
) -> VoiceChatResponse:
    temp_input_path: Path | None = None
    current_node_id = current_node_id.strip()
    if not current_node_id:
        raise HTTPException(status_code=422, detail="current_node_id cannot be empty")

    suffix = Path(audio_file.filename or "voice_input.wav").suffix or ".wav"
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_input:
            temp_input_path = Path(tmp_input.name)

        audio_bytes = await audio_file.read()
        if not audio_bytes:
            raise HTTPException(status_code=400, detail="audio_file is empty")
        await asyncio.to_thread(temp_input_path.write_bytes, audio_bytes)

        user_text = (await asr_transcribe(temp_input_path)).strip()
        if not user_text:
            raise HTTPException(status_code=502, detail="ASR returned empty text")

        interview_result = await _run_interview_turn(
            current_node_id=current_node_id,
            user_text=user_text,
        )
        audio_reply_bytes, audio_mime = await tts_synthesize(interview_result.ai_message)

        return VoiceChatResponse(
            user_text=user_text,
            score=interview_result.score,
            evaluation_reason=interview_result.evaluation_reason,
            action_taken=interview_result.action_taken,
            next_node_id=interview_result.next_node_id,
            concept_name=interview_result.concept_name,
            ai_message=interview_result.ai_message,
            audio_base64=base64.b64encode(audio_reply_bytes).decode("utf-8"),
            audio_mime=audio_mime,
        )
    finally:
        await audio_file.close()
        if temp_input_path is not None:
            temp_input_path.unlink(missing_ok=True)


def _require_question_bank() -> KnowledgeBase:
    if question_bank_error:
        raise HTTPException(status_code=503, detail=f"question bank unavailable: {question_bank_error}")
    if question_bank is None:
        raise HTTPException(status_code=503, detail="question bank is not initialized")
    return question_bank


def _serialize_question_bank_item(item: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": str(item.get("id", "")),
        "role": str(item.get("role", "")),
        "category": str(item.get("category", "technical")),
        "difficulty": str(item.get("difficulty", "medium")),
        "question": str(item.get("question", "")),
        "keywords": list(item.get("keywords", []) or []),
        "expected_points": list(item.get("expected_points", []) or []),
        "excellent_answer": str(item.get("excellent_answer", "")),
        "followups": list(item.get("followups", []) or []),
        "tags": list(item.get("tags", []) or []),
        "source": str(item.get("source", "")),
        "question_type": _question_bank_question_type(item),
    }


QUESTION_BANK_TYPE_BEHAVIORAL_TERMS = (
    "自我介绍",
    "优点",
    "缺点",
    "团队",
    "团队合作",
    "冲突",
    "压力",
    "抗压",
    "沟通",
    "协作",
    "职业规划",
    "加班",
    "挫折",
    "失败",
    "behavior",
    "star",
    "teamwork",
    "strength",
    "weakness",
    "career plan",
    "overtime",
)

QUESTION_BANK_TYPE_PROJECT_TERMS = (
    "项目",
    "项目经历",
    "项目深挖",
    "你在项目中",
    "负责",
    "主导",
    "难点",
    "技术难点",
    "量化",
    "成果",
    "业务结果",
    "系统开发",
    "project",
    "project experience",
    "module owner",
)

QUESTION_BANK_TYPE_ARCHITECTURE_TERMS = (
    "架构",
    "系统设计",
    "高并发",
    "分布式",
    "缓存",
    "redis",
    "mysql",
    "消息队列",
    "mq",
    "削峰",
    "限流",
    "熔断",
    "降级",
    "一致性",
    "微服务",
    "可用性",
    "扩展性",
    "吞吐",
    "architecture",
    "system design",
)

QUESTION_BANK_ROLE_FALLBACK = "java"

QUESTION_BANK_UI_TYPES = {
    "technical",
    "scenario",
    "behavioral",
}

QUESTION_BANK_UI_TYPE_ALIASES = {
    "technical": "technical",
    "scenario": "scenario",
    "behavioral": "behavioral",
    "technical_knowledge": "technical",
    "scene_architecture": "scenario",
    "behavioral_interview": "behavioral",
    "project_deep_dive": "behavioral",
}


def _question_bank_text_blob(item: Dict[str, Any]) -> str:
    parts: List[str] = [
        str(item.get("question", "") or ""),
        str(item.get("excellent_answer", "") or ""),
        *[str(value) for value in list(item.get("keywords", []) or [])],
        *[str(value) for value in list(item.get("expected_points", []) or [])],
        *[str(value) for value in list(item.get("tags", []) or [])],
    ]
    return " ".join(part for part in parts if part).lower()


def _question_bank_contains_any(text: str, terms: tuple[str, ...]) -> bool:
    return any(term in text for term in terms)


def _question_bank_question_type(item: Dict[str, Any]) -> str:
    raw_type = str(item.get("type", "")).strip().lower()
    raw_category = str(item.get("category", "")).strip().lower()
    text = _question_bank_text_blob(item)

    if raw_type in QUESTION_BANK_UI_TYPES:
        return raw_type
    if raw_category in QUESTION_BANK_UI_TYPES:
        return raw_category
    if raw_category in {"battle_opening", "battle_followup", "scenario"}:
        return "scenario"
    if raw_category == "behavioral":
        return "behavioral"
    if raw_category:
        return "technical"
    if _question_bank_contains_any(text, QUESTION_BANK_TYPE_BEHAVIORAL_TERMS):
        return "behavioral"
    if _question_bank_contains_any(text, QUESTION_BANK_TYPE_ARCHITECTURE_TERMS):
        return "scenario"
    return "technical"


@app.get("/api/question-bank/search")
async def api_question_bank_search(
    q: str = Query(default="", description="搜索关键词"),
    role: str = Query(default=QUESTION_BANK_ROLE_FALLBACK, description="role filter"),
    category: str = Query(default="", description="题目分类"),
    page: int = Query(default=1, ge=1, description="页码，从 1 开始"),
    limit: int = Query(default=24, ge=1, le=100, description="返回条数"),
) -> Dict[str, Any]:
    kb = _require_question_bank()
    raw_role = str(role or "").strip()
    is_all_roles = raw_role.lower() in {"all", "global", "*"}
    normalized_role = "all" if is_all_roles else kb.normalize_role(role)
    role_items = kb.items if is_all_roles else kb.role_items.get(normalized_role, [])
    normalized_category = QUESTION_BANK_UI_TYPE_ALIASES.get(str(category or "").strip(), str(category or "").strip())
    fetch_limit = max(limit * 4, 48) if is_all_roles else max(len(role_items), limit)

    if str(q).strip():
        ranked_items = kb.search(normalized_role, q, limit=fetch_limit)
    else:
        ranked_items = kb.browse_items(normalized_role, limit=fetch_limit)

    if normalized_category:
        if normalized_category in QUESTION_BANK_UI_TYPES:
            ranked_items = [item for item in ranked_items if _question_bank_question_type(item) == normalized_category]
        else:
            ranked_items = [
                item
                for item in ranked_items
                if str(item.get("category", "technical")).strip() == normalized_category
            ]

    total = len(ranked_items)
    start = (page - 1) * limit
    end = start + limit
    items = ranked_items[start:end]
    total_pages = max(1, (total + limit - 1) // limit) if total else 0

    return {
        "role": normalized_role,
        "query": q,
        "category": normalized_category,
        "role_total": len(role_items),
        "total": total,
        "page": page,
        "page_size": limit,
        "total_pages": total_pages,
        "has_prev": page > 1,
        "has_next": end < total,
        "retrieval_mode": kb.retrieval_mode,
        "items": [_serialize_question_bank_item(item) for item in items],
    }


@app.get("/api/question-bank/categories")
async def api_question_bank_categories(
    role: str = Query(default=QUESTION_BANK_ROLE_FALLBACK, description="role filter"),
) -> Dict[str, Any]:
    kb = _require_question_bank()
    normalized_role = kb.normalize_role(role)
    role_items = kb.role_items.get(normalized_role, [])
    categories: Dict[str, int] = {}
    question_types: Dict[str, int] = {key: 0 for key in QUESTION_BANK_UI_TYPES}

    for item in role_items:
        category = str(item.get("category", "technical")).strip() or "technical"
        categories[category] = categories.get(category, 0) + 1
        question_type = _question_bank_question_type(item)
        question_types[question_type] = question_types.get(question_type, 0) + 1

    return {
        "role": normalized_role,
        "total": len(role_items),
        "categories": categories,
        "question_types": question_types,
    }


@app.get("/api/ai-search/stream")
async def api_ai_search_stream(
    query: str | None = Query(default=None, description="用户查询"),
    q: str | None = Query(default=None, description="兼容旧参数：用户查询"),
    role: str = Query(default=ROLE_FALLBACK, description="岗位方向"),
    mode: str = Query(default="balanced", description="回答风格"),
    session_id: str = Query(default="", description="会话 ID"),
    include_video: bool | None = Query(default=None, description="是否补充视频学习来源"),
    include_bilibili: bool | None = Query(default=None, description="兼容旧参数：是否补充 B 站来源"),
):
    from fastapi.responses import StreamingResponse

    service = _require_ai_search_service()
    resolved_query = _clean_text(query or q or "")
    if not resolved_query:
        raise HTTPException(status_code=422, detail="query is required")

    async def event_stream():
        queue: asyncio.Queue[tuple[str, Dict[str, Any]] | None] = asyncio.Queue()

        async def put_event(event: str, data: Dict[str, Any]) -> None:
            await queue.put((event, data))

        async def stream_answer_live(
            *,
            cleaned_query: str,
            normalized_role: str,
            mode_used: str,
            docs: List[Any],
        ) -> List[Dict[str, Any]]:
            material_tags = ["资料抽屉", "首轮入池", "网页资料"]
            video_count = len([doc for doc in docs if getattr(doc, "source_type", "") == "video"])
            if video_count:
                material_tags.append("视频拓展")
            await put_event(
                "workflow_step",
                _workflow_step_payload("materials", "done", material_tags, 58, "首轮资料已经入池并写入资料抽屉，准备基于网页与视频结果进入交叉阅读。"),
            )
            await put_event(
                "workflow_step",
                _workflow_step_payload("answer", "active", ["FastAPI SSE", "结构化段落", "逐段生成", "流式回答"], 68, "正在基于最终资料集合逐段生成正文，通过 SSE 流式向前端持续输出答案。"),
            )
            await put_event(
                "answer_start",
                {
                    "title": _answer_headline_by_mode(mode_used),
                    "kicker": _answer_kicker_by_mode(mode_used),
                    "mode": mode_used,
                },
            )

            streamed_parts: List[str] = []
            section_started = True
            section_key = "section-1"
            await put_event(
                "section_start",
                {
                    "section_key": section_key,
                    "title": _answer_section_title_by_mode(mode_used),
                    "type": "section",
                },
            )

            try:
                prompt = service.build_stream_answer_prompt(cleaned_query, normalized_role, mode_used, docs)
                llm_params = _stream_llm_params_by_mode(mode_used)
                async for chunk in ai_search_llm_generate_stream(prompt, **llm_params):
                    text = str(chunk or "").replace("\r\n", "\n")
                    if not text:
                        continue
                    streamed_parts.append(text)
                    await put_event("answer_delta", {"section_key": section_key, "text": text})

                streamed_text = "".join(streamed_parts).strip()
                if streamed_text:
                    sections = service.coerce_stream_sections(
                        streamed_text,
                        cleaned_query,
                        normalized_role,
                        mode_used,
                        docs,
                    )
                    citations = list(sections[0].get("citations", []) or []) if sections else []
                    if section_started:
                        await put_event("section_done", {"section_key": section_key, "citations": citations})
                    await put_event(
                        "workflow_step",
                        _workflow_step_payload("answer", "done", ["FastAPI SSE", "结构化段落", "逐段生成", "正文完成"], 86, "正文段落已经全部输出完成，接下来整理 source_id 与正文观点之间的引用映射。"),
                    )
                    return sections
            except Exception as exc:
                if streamed_parts:
                    streamed_text = "".join(streamed_parts).strip()
                    try:
                        sections = service.coerce_stream_sections(
                            streamed_text,
                            cleaned_query,
                            normalized_role,
                            mode_used,
                            docs,
                        )
                        citations = list(sections[0].get("citations", []) or []) if sections else []
                        if section_started:
                            await put_event("section_done", {"section_key": section_key, "citations": citations})
                        await put_event(
                            "workflow_step",
                            _workflow_step_payload("answer", "done", ["FastAPI SSE", "结构化段落", "逐段生成", "正文完成"], 86, "正文段落已经全部输出完成，接下来整理 source_id 与正文观点之间的引用映射。"),
                        )
                        return sections
                    except AISearchServiceError:
                        pass
                raise AISearchServiceError(f"回答模型当前不可用，无法完成正文生成。上游错误：{str(exc) or '未知错误'}", status_code=503)

        async def produce_events() -> None:
            cleaned_query = resolved_query
            normalized_role = _resolve_role(role, cleaned_query)
            mode_used = _normalize_mode(mode)
            include_video_enabled = include_video if include_video is not None else (include_bilibili if include_bilibili is not None else True)
            session_token = session_id or f"search-{uuid.uuid4().hex[:12]}"
            search_started_at = time.perf_counter()
            combined_references: List[Dict[str, Any]] = []
            answer_task: asyncio.Task[List[Dict[str, Any]]] | None = None

            try:
                understand_started_at = time.perf_counter()
                focus_tags = _focus_terms(cleaned_query, 5)
                await put_event(
                    "workflow_step",
                    _workflow_step_payload("understand", "active", ["角色判定", "查询扩展", *focus_tags[:3]], 10, "先拆问题本身，识别主题、目标、回答形态和检索边界。"),
                )

                plan = service._resolve_search_plan(mode_used)
                web_variants = _build_query_variants(cleaned_query, mode_used)
                broad_variants = web_variants[: plan.broad_query_count]
                refine_variants = web_variants[plan.broad_query_count : plan.broad_query_count + plan.refine_query_count]
                video_variants = _build_video_query_variants(cleaned_query, mode_used)[: plan.video_query_count] if include_video_enabled else []
                role_label = {
                    "cybersec": "网络安全",
                    "web_frontend": "前端",
                    "backend": "后端",
                    "database": "数据库",
                    "cloud": "云原生",
                    "llm": "大模型",
                    "mobile": "移动端",
                    "algorithm": "算法",
                    "system_design": "系统设计",
                    "data": "数据",
                }.get(normalized_role, "通用主题")
                understand_tags = [role_label, "网页检索", "检索计划"]
                if video_variants:
                    understand_tags.append("视频检索")
                understand_tags.extend(_focus_terms(cleaned_query, 2))
                understand_elapsed_ms = int((time.perf_counter() - understand_started_at) * 1000)
                if understand_elapsed_ms < 720:
                    await asyncio.sleep((720 - understand_elapsed_ms) / 1000)
                await put_event(
                    "workflow_step",
                    _workflow_step_payload(
                        "understand",
                        "active",
                        understand_tags[:5],
                        16,
                        f"已识别为{role_label}问题，正在扩展网页与视频 query，并确认首轮召回与后续补盲策略。",
                    ),
                )
                await put_event(
                    "workflow_step",
                    _workflow_step_payload("understand", "done", understand_tags[:5], 22, "意图拆解、角色判断和检索计划已经完成，开始进入并行召回。"),
                )
                await put_event(
                    "workflow_step",
                    _workflow_step_payload(
                        "search",
                        "active",
                        ["Tavily API", "并行召回", "结果扩展", *(["原生视频源"] if include_video_enabled else [])],
                        28,
                        "开始调度 Tavily 与原生视频补源链路，先发起首轮网页检索并并行补齐视频来源。",
                    ),
                )

                search_attempts = 0
                errors: List[AISearchServiceError] = []
                collected_docs: List[Any] = []

                video_task: asyncio.Task[tuple[List[List[Any]], List[AISearchServiceError]]] | None = None
                native_video_task: asyncio.Task[tuple[List[Any], List[AISearchServiceError], int]] | None = None
                if video_variants:
                    video_task = asyncio.create_task(
                        service._fetch_tavily_batches(
                            video_variants,
                            search_depth=plan.video_depth,
                            max_results=plan.video_max_results,
                            timeout_seconds=plan.video_timeout,
                        )
                    )
                if include_video_enabled:
                    native_video_task = asyncio.create_task(
                        service._fetch_native_video_docs(
                            cleaned_query,
                            mode_used,
                            limit=plan.extra_video_limit,
                        )
                    )

                broad_batches, broad_errors = await service._fetch_tavily_batches(
                    broad_variants,
                    search_depth=plan.broad_depth,
                    max_results=plan.max_results,
                    timeout_seconds=plan.timeout,
                )
                search_attempts += len(broad_variants)
                errors.extend(broad_errors)
                for batch in broad_batches:
                    collected_docs.extend(batch)

                seed_web_target = plan.seed_web_target
                seed_doc_limit = plan.seed_doc_limit
                web_docs = service._rank_docs(collected_docs, want_video=False, domain_cap=plan.stage_one_domain_cap, query=cleaned_query, role=normalized_role)
                if len(web_docs) < seed_web_target and refine_variants:
                    seed_variants = refine_variants[:1] if mode_used == "fast" else refine_variants[: min(2, len(refine_variants))]
                    refine_variants = refine_variants[len(seed_variants) :]
                    seed_batches, seed_errors = await service._fetch_tavily_batches(
                        seed_variants,
                        search_depth=plan.refine_depth,
                        max_results=plan.max_results,
                        timeout_seconds=plan.timeout,
                    )
                    search_attempts += len(seed_variants)
                    errors.extend(seed_errors)
                    for batch in seed_batches:
                        collected_docs.extend(batch)
                    web_docs = service._rank_docs(collected_docs, want_video=False, domain_cap=plan.final_domain_cap, query=cleaned_query, role=normalized_role)

                if not web_docs:
                    if errors:
                        first_error = errors[0]
                        raise AISearchServiceError(first_error.message, status_code=first_error.status_code)
                    raise AISearchServiceError("Tavily 没有返回可用的学习资料。", status_code=502)

                seed_docs = web_docs[: max(seed_web_target, min(len(web_docs), seed_doc_limit))]
                seed_references = [service._serialize_doc(doc) for doc in seed_docs]
                combined_references = _merge_reference_items(combined_references, seed_references)

                await put_event(
                    "workflow_step",
                    _workflow_step_payload(
                        "search",
                        "done",
                        ["Tavily API", "结果重排", "多源补全", *(["原生视频源"] if include_video_enabled else [])],
                        36,
                        "首轮搜索已经返回一批网页结果，正在继续补足更高价值来源并做结果重排。",
                    ),
                )
                await asyncio.sleep(0.12)
                await put_event(
                    "workflow_step",
                    _workflow_step_payload(
                        "materials",
                        "active",
                        ["资料抽屉", "materials_batch", *(_top_reference_tags(seed_references) or ["学习资料", "首轮入池"])],
                        46,
                        "先整理首批高价值资料并写入资料抽屉，后续追加结果会继续以 materials_batch 方式增量进入。",
                    ),
                )
                await put_event("materials_batch", {"items": seed_references, "append": False, "phase": "seed"})
                if mode_used == "fast":
                    answer_task = asyncio.create_task(
                        stream_answer_live(
                            cleaned_query=cleaned_query,
                            normalized_role=normalized_role,
                            mode_used=mode_used,
                            docs=seed_docs,
                        )
                    )

                if mode_used == "deep" and plan.second_pass_query_count:
                    followup_variants = _build_deep_followup_variants(cleaned_query, seed_docs, role=normalized_role)[: plan.second_pass_query_count]
                    if followup_variants:
                        await put_event(
                            "workflow_step",
                            _workflow_step_payload(
                                "search",
                                "active",
                                ["Tavily API", "二次检索", "结果补盲", "深度扩展"],
                                54,
                                "根据首轮资料继续补盲，补源码、案例、争议点和更细的研究线索。",
                            ),
                        )
                        followup_batches, followup_errors = await service._fetch_tavily_batches(
                            followup_variants,
                            search_depth=plan.refine_depth,
                            max_results=plan.max_results,
                            timeout_seconds=plan.timeout + 1,
                        )
                        search_attempts += len(followup_variants)
                        errors.extend(followup_errors)
                        for batch in followup_batches:
                            collected_docs.extend(batch)
                elif refine_variants:
                    refine_batches, refine_errors = await service._fetch_tavily_batches(
                        refine_variants,
                        search_depth=plan.refine_depth,
                        max_results=plan.max_results,
                        timeout_seconds=plan.timeout,
                    )
                    search_attempts += len(refine_variants)
                    errors.extend(refine_errors)
                    for batch in refine_batches:
                        collected_docs.extend(batch)

                final_video_docs: List[Any] = []
                native_video_docs: List[Any] = []
                if video_task is not None:
                    video_batches, video_errors = await video_task
                    search_attempts += len(video_variants)
                    errors.extend(video_errors)
                    final_video_docs = [doc for batch in video_batches for doc in batch]
                if native_video_task is not None:
                    native_video_docs, native_video_errors, native_video_attempts = await native_video_task
                    search_attempts += native_video_attempts
                    errors.extend(native_video_errors)
                broad_video_docs = [doc for doc in collected_docs if getattr(doc, "source_type", "") == "video"]
                if final_video_docs or native_video_docs or broad_video_docs:
                    final_video_docs = await service._finalize_video_docs(
                        native_video_docs + final_video_docs + broad_video_docs,
                        query=cleaned_query,
                        role=normalized_role,
                        limit=plan.extra_video_limit,
                    )

                final_web_docs = service._rank_docs(
                    collected_docs,
                    want_video=False,
                    domain_cap=plan.final_domain_cap,
                    query=cleaned_query,
                    role=normalized_role,
                )
                warning = ""
                if len(final_web_docs) < plan.web_target:
                    if mode_used == "fast" and final_web_docs:
                        final_docs = final_web_docs[: max(18, min(len(final_web_docs), 24))] + final_video_docs
                        warning = f"Tavily 本轮搜索部分超时，先返回 {len(final_web_docs)} 条网页资料和 {len(final_video_docs)} 条视频资料。"
                    elif len(final_web_docs) >= _partial_success_threshold(mode_used):
                        final_docs = final_web_docs[: min(len(final_web_docs), plan.web_target)] + final_video_docs
                        warning = f"Tavily 本轮搜索未凑满目标数量，先返回 {len(final_web_docs)} 条网页资料和 {len(final_video_docs)} 条视频资料。"
                    else:
                        if errors:
                            first_error = errors[0]
                            raise AISearchServiceError(
                                f"Tavily 检索未能稳定返回至少 {plan.web_target} 条网页资料。上游错误：{first_error.message}",
                                status_code=first_error.status_code,
                            )
                        raise AISearchServiceError(
                            f"Tavily 检索结果不足，至少需要 {plan.web_target} 条网页资料，当前仅拿到 {len(final_web_docs)} 条。",
                            status_code=502,
                        )
                else:
                    final_docs = final_web_docs[: plan.web_target] + final_video_docs
                final_references = [service._serialize_doc(doc) for doc in final_docs]
                appended_references = [item for item in final_references if item.get("id") not in {ref.get("id") for ref in combined_references}]
                if appended_references:
                    combined_references = _merge_reference_items(combined_references, appended_references)
                    await put_event("materials_batch", {"items": appended_references, "append": True, "phase": "final"})

                if answer_task is None:
                    final_answer_docs = final_docs[: max(plan.seed_doc_limit, min(len(final_docs), 14 if mode_used == "interview" else 18))]
                    await put_event(
                        "workflow_step",
                        _workflow_step_payload(
                            "materials",
                            "active",
                            ["最终重排", "学习资料", "网页资料", *(["视频拓展"] if final_video_docs else [])],
                            62,
                            "资料集合已经稳定，最终重排已完成，开始基于终态资料组织正文回答。",
                        ),
                    )
                    answer_task = asyncio.create_task(
                        stream_answer_live(
                            cleaned_query=cleaned_query,
                            normalized_role=normalized_role,
                            mode_used=mode_used,
                            docs=final_answer_docs,
                        )
                    )

                sections = await answer_task

                search_meta = {
                    **service._build_meta_summary(
                        final_docs,
                        provider="tavily",
                        search_attempts=search_attempts,
                        guaranteed_min_web_count=0 if mode_used == "fast" else plan.web_target,
                        warning=warning,
                    ),
                    "seed_material_count": len(seed_references),
                    "stream_started": True,
                    "materials_streamed_count": len(combined_references),
                }
                prepared = {
                    "session_id": session_token,
                    "query": cleaned_query,
                    "role": normalized_role,
                    "mode_used": mode_used,
                    "docs": final_docs,
                    "references": final_references,
                    "search_meta": search_meta,
                }
                payload = service.finalize_payload(prepared, sections)
                normalized = _normalize_ai_search_payload(payload)
                citation_count = len(normalized.get("citations", []) or [])
                await put_event("workflow_step", _workflow_step_payload("citations", "active", ["source_id 映射", "交叉验证", "引用校对"], 94, "正在把正文观点、段落锚点和资料来源进行 source_id 映射校对。"))
                await put_event("citations_ready", {"count": citation_count})
                await asyncio.sleep(0.08)
                await put_event("workflow_step", _workflow_step_payload("citations", "done", ["source_id 映射", "交叉验证", "引用校对"], 100, "引用整理完成，这一轮搜索、回答和资料映射已经闭环。"))
                await put_event("related_queries", {"items": normalized.get("related_queries", [])})
                await put_event("complete", normalized)
            except AISearchServiceError as exc:
                await put_event("error_message", {"message": exc.message, "code": exc.status_code})
            except Exception as exc:
                await put_event("error_message", {"message": str(exc) or "AI 搜索流式请求失败", "code": 500})
            finally:
                if answer_task is not None and not answer_task.done():
                    answer_task.cancel()
                    with contextlib.suppress(Exception):
                        await answer_task
                await queue.put(None)

        producer = asyncio.create_task(produce_events())
        try:
            while True:
                item = await queue.get()
                if item is None:
                    break
                event, data = item
                yield _serialize_ai_search_event(event, data)
        finally:
            if not producer.done():
                producer.cancel()
                with contextlib.suppress(Exception):
                    await producer

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )



@app.get("/api/history")
async def api_history(role: str | None = Query(default=None)) -> Dict[str, Any]:
    return {"sessions": storage.list_history(role=role)}


def _build_history_export_text(payload: Dict[str, Any]) -> str:
    session = payload.get("session", {}) or {}
    turns: List[Dict[str, Any]] = list(payload.get("turns", []) or [])
    report = payload.get("report")

    role = str(session.get("role", "")).strip() or "-"
    input_mode = str(session.get("input_mode", "")).strip() or "-"
    started_at = str(session.get("started_at", "")).strip() or "-"
    ended_at = str(session.get("ended_at", "")).strip() or "-"
    overall_score = session.get("overall_score")

    lines: List[str] = [
        "=== Interview Session ===",
        f"Session ID: {session.get('id', '-')}",
        f"Role: {role}",
        f"Input Mode: {input_mode}",
        f"Started At: {started_at}",
        f"Ended At: {ended_at}",
        f"Overall Score: {overall_score if overall_score is not None else '-'}",
        "",
        "=== Transcript ===",
    ]

    if not turns:
        lines.append("(empty)")
    else:
        for item in turns:
            speaker = str(item.get("speaker", "unknown")).strip() or "unknown"
            text = str(item.get("text", "")).strip()
            created_at = str(item.get("created_at", "")).strip()
            prefix = f"[{created_at}] " if created_at else ""
            lines.append(f"{prefix}{speaker}: {text}")

    if report and isinstance(report, dict):
        scores = report.get("scores", {}) if isinstance(report.get("scores"), dict) else {}
        lines.extend(
            [
                "",
                "=== Report Summary ===",
                f"Hard Score: {scores.get('hard', '-')}",
                f"Soft Score: {scores.get('soft', '-')}",
                f"Overall Score: {scores.get('overall', '-')}",
            ]
        )

        strengths = list(report.get("strengths", []) or [])
        weaknesses = list(report.get("weaknesses", []) or [])
        suggestions = list(report.get("suggestions", []) or [])

        if strengths:
            lines.append("Strengths:")
            lines.extend([f"- {item}" for item in strengths])
        if weaknesses:
            lines.append("Weaknesses:")
            lines.extend([f"- {item}" for item in weaknesses])
        if suggestions:
            lines.append("Suggestions:")
            lines.extend([f"- {item}" for item in suggestions])

        question_scores = list(report.get("question_scores", []) or [])
        if question_scores:
            lines.append("Question Scores:")
            for item in question_scores:
                if not isinstance(item, dict):
                    continue
                question = str(item.get("question", "")).strip() or "(unknown question)"
                score = item.get("score")
                attempts = item.get("attempts")
                reason = str(item.get("reason", "")).strip()
                suggestion = str(item.get("suggestion", "")).strip()

                meta_parts: List[str] = []
                if score is not None:
                    meta_parts.append(f"score={score}")
                if attempts is not None:
                    meta_parts.append(f"attempts={attempts}")
                meta = f" [{' | '.join(meta_parts)}]" if meta_parts else ""
                lines.append(f"- {question}{meta}")
                if reason:
                    lines.append(f"  reason: {reason}")
                if suggestion:
                    lines.append(f"  suggestion: {suggestion}")

        thinking_trace = list(report.get("thinking_trace", []) or [])
        if thinking_trace:
            lines.append("AI Decision Trace:")
            for item in thinking_trace:
                if not isinstance(item, dict):
                    continue
                step = str(item.get("step", "")).strip() or "step"
                action = str(item.get("action", "")).strip()
                turn = item.get("turn")
                score = item.get("score")
                content = str(item.get("content", "")).strip()
                question = str(item.get("question", "")).strip()

                meta_parts: List[str] = [step]
                if action:
                    meta_parts.append(f"action={action}")
                if turn is not None:
                    meta_parts.append(f"turn={turn}")
                if score is not None:
                    meta_parts.append(f"score={score}")
                lines.append(f"- [{' | '.join(meta_parts)}] {content}")
                if question:
                    lines.append(f"  question: {question}")

    return "\n".join(lines).strip() + "\n"


@app.get("/api/history/{session_id}")
async def api_history_detail(session_id: str) -> Dict[str, Any]:
    payload = storage.get_history_detail(session_id)
    if not payload:
        raise HTTPException(status_code=404, detail="session not found")
    return payload


@app.get("/api/history/{session_id}/export.txt")
async def api_history_export_text(session_id: str) -> Response:
    payload = storage.get_history_detail(session_id)
    if not payload:
        raise HTTPException(status_code=404, detail="session not found")

    export_text = _build_history_export_text(payload)
    filename = f"interview-{session_id[:8]}.txt"
    return Response(
        content=export_text,
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.delete("/api/history/{session_id}")
async def api_history_delete_session(session_id: str) -> Dict[str, Any]:
    deleted = storage.delete_session(session_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="session not found")
    return {"deleted": True, "session_id": session_id}


@app.delete("/api/history")
async def api_history_delete_all(role: str | None = Query(default=None)) -> Dict[str, Any]:
    deleted_count = storage.delete_history(role=role)
    return {"deleted_count": deleted_count, "role": role}


@app.get("/api/ai-search/thumbnail")
async def api_ai_search_thumbnail(
    url: str = Query(..., description="远程封面 URL"),
    page_url: str | None = Query(default=None, description="原页面 URL，用于补充 Referer"),
):
    target = str(url or "").strip()
    parsed = urllib_parse.urlparse(target)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise HTTPException(status_code=400, detail="invalid thumbnail url")

    host = parsed.netloc.lower()
    page_target = str(page_url or "").strip()
    page_parsed = urllib_parse.urlparse(page_target)
    page_origin = f"{page_parsed.scheme}://{page_parsed.netloc}" if page_parsed.scheme in {"http", "https"} and page_parsed.netloc else ""
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    if page_origin:
        headers["Referer"] = page_target
        headers["Origin"] = page_origin
    elif "hdslb.com" in host or "bilibili.com" in host:
        headers["Referer"] = "https://www.bilibili.com/"
    elif "ytimg.com" in host or "youtube.com" in host:
        headers["Referer"] = "https://www.youtube.com/"
    elif "51cto" in host:
        headers["Referer"] = "https://edu.51cto.com/"
    elif "imooc.com" in host:
        headers["Referer"] = "https://www.imooc.com/"
    elif "study.163.com" in host or "open.163.com" in host or "icourse163.org" in host:
        headers["Referer"] = "https://study.163.com/"
    elif "xuetangx.com" in host:
        headers["Referer"] = "https://www.xuetangx.com/"
    elif "woniuxy.com" in host:
        headers["Referer"] = "https://www.woniuxy.com/"
    elif "kanxue.com" in host:
        headers["Referer"] = "https://www.kanxue.com/"
    elif "ichunqiu.com" in host:
        headers["Referer"] = "https://www.ichunqiu.com/"
    elif "bugbank.cn" in host:
        headers["Referer"] = "https://www.bugbank.cn/"
    elif "ms08067.com" in host:
        headers["Referer"] = "https://www.ms08067.com/"

    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            remote = await client.get(target, headers=headers)
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="thumbnail fetch timeout") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="thumbnail fetch failed") from exc

    if remote.status_code >= 400:
        raise HTTPException(status_code=remote.status_code, detail="remote thumbnail unavailable")

    media_type = remote.headers.get("content-type", "image/jpeg").split(";", 1)[0].strip() or "image/jpeg"
    if not media_type.startswith("image/"):
        raise HTTPException(status_code=502, detail="remote resource is not an image")

    return Response(
        content=remote.content,
        media_type=media_type,
        headers={"Cache-Control": "public, max-age=86400"},
    )



@app.get("/api/growth")
async def api_growth(role: str | None = Query(default=None)) -> Dict[str, Any]:
    return {"points": storage.growth_curve(role=role)}


@app.get("/api/dashboard/summary")
async def api_dashboard_summary(role: str | None = Query(default=None)) -> Dict[str, Any]:
    normalized_role = question_bank.normalize_role(role) if role and question_bank is not None else role
    return storage.dashboard_summary(role=normalized_role)


@app.websocket("/ws/resume-agent")
async def ws_resume_agent(ws: WebSocket) -> None:
    await ws.accept()
    current_state = create_initial_resume_state()

    try:
        while True:
            raw = await ws.receive_text()
            payload = json.loads(raw)
            if not isinstance(payload, dict):
                await ws.send_json({"type": "error", "message": "Payload 必须是 JSON 对象。"})
                continue

            if payload.get("reset_history"):
                current_state = create_initial_resume_state(
                    resume_data=current_state.get("resume_data"),
                    target_jd=_compact_resume_agent_target_jd(current_state.get("target_jd", "")),
                )

            user_message = str(payload.get("message", payload.get("user_message", "")) or "").strip()
            if not user_message:
                await ws.send_json({"type": "error", "message": "message 不能为空。"})
                continue

            incoming_resume_data = payload.get("resume_data")
            if isinstance(incoming_resume_data, dict):
                current_state["resume_data"] = ensure_resume_data(incoming_resume_data)

            if "target_jd" in payload:
                current_state["target_jd"] = _compact_resume_agent_target_jd(payload.get("target_jd", ""))

            if resume_editor_graph is None:
                await ws.send_json(
                    {
                        "type": "error",
                        "message": resume_editor_graph_error or "简历 LangGraph 尚未初始化成功。",
                    }
                )
                continue

            compact_history = _compact_resume_agent_history(
                list(current_state.get("messages", [])),
                settings.resume_agent_history_turns,
            )
            turn_messages = [
                *compact_history,
                HumanMessage(content=user_message),
            ]
            turn_state = create_initial_resume_state(
                messages=turn_messages,
                resume_data=current_state.get("resume_data"),
                target_jd=_compact_resume_agent_target_jd(current_state.get("target_jd", "")),
            )

            working_messages = list(turn_state.get("messages", []))
            latest_resume_data = ensure_resume_data(turn_state.get("resume_data"))
            final_state_output: Dict[str, Any] | None = None
            streamed_any_chunk = False

            async for event in resume_editor_graph.astream_events(turn_state, version="v2"):
                event_type = str(event.get("event", "") or "")
                event_name = str(event.get("name", "") or "")
                event_data = event.get("data", {}) or {}

                if event_type == "on_chat_model_stream":
                    chunk_text = _extract_stream_chunk_text(event_data.get("chunk"))
                    if chunk_text:
                        streamed_any_chunk = True
                        await ws.send_json({"type": "chat_chunk", "content": chunk_text})
                    continue

                if event_type != "on_chain_end":
                    continue

                output = event_data.get("output")
                if (
                    isinstance(output, dict)
                    and isinstance(output.get("messages"), list)
                    and isinstance(output.get("resume_data"), dict)
                ):
                    final_state_output = output

                if event_name in {"agent", "tools"}:
                    working_messages.extend(_extract_messages_from_graph_output(output))
                    continue

                if event_name == "merge_tool_updates":
                    maybe_resume = _extract_resume_from_graph_output(output)
                    if maybe_resume is not None and maybe_resume != latest_resume_data:
                        latest_resume_data = maybe_resume
                        await ws.send_json({"type": "resume_updated", "payload": latest_resume_data})
                    continue

                if event_name == "LangGraph":
                    maybe_resume = _extract_resume_from_graph_output(output)
                    if maybe_resume is not None and maybe_resume != latest_resume_data:
                        latest_resume_data = maybe_resume
                        await ws.send_json({"type": "resume_updated", "payload": latest_resume_data})

            if final_state_output is not None:
                final_messages = _extract_messages_from_graph_output(final_state_output)
                if final_messages:
                    current_state["messages"] = _compact_resume_agent_history(
                        final_messages,
                        settings.resume_agent_history_turns,
                    )
                else:
                    current_state["messages"] = _compact_resume_agent_history(
                        working_messages,
                        settings.resume_agent_history_turns,
                    )
                current_state["resume_data"] = _extract_resume_from_graph_output(final_state_output) or latest_resume_data
            else:
                current_state["messages"] = _compact_resume_agent_history(
                    working_messages,
                    settings.resume_agent_history_turns,
                )
                current_state["resume_data"] = latest_resume_data

            final_assistant_message = ""
            for message in reversed(current_state.get("messages", [])):
                if isinstance(message, AIMessage):
                    final_assistant_message = str(message.content or "").strip()
                    if final_assistant_message:
                        break

            if final_assistant_message and not streamed_any_chunk:
                await ws.send_json({"type": "assistant_message", "content": final_assistant_message})

            await ws.send_json(
                {
                    "type": "turn_complete",
                    "assistant_message": final_assistant_message,
                    "resume_data": current_state.get("resume_data"),
                    "target_jd": _compact_resume_agent_target_jd(current_state.get("target_jd", "")),
                }
            )
            await ws.send_json({"type": "chat_done"})
    except WebSocketDisconnect:
        print("Resume WebSocket Client disconnected")
        return
    except Exception as exc:
        try:
            await ws.send_json({"type": "error", "message": str(exc)})
        except RuntimeError:
            return


@app.websocket("/ws/interview")
async def ws_interview(ws: WebSocket) -> None:
    await ws.accept()
    session = SessionState()

    async def process_user_text(user_text: str, duration_ms: int = 0, utterance_id: str = "") -> None:
        llm_started = False
        try:
            clean = user_text.strip()
            if not clean:
                await send_event(ws, "error", {"code": 400, "message": "empty input"})
                return

            session.last_metrics = estimate_speech_metrics(clean, duration_ms)
            session.state["last_user_text"] = clean
            session.state["metrics"] = {**session.state.get("metrics", {}), **session.last_metrics}
            _persist_user_turn(session, clean)
            await send_event(ws, "analysis_metrics", session.last_metrics)
            if utterance_id:
                await send_event(ws, "asr_text", {"text": clean, "utterance_id": utterance_id})

            llm_started = True
            await send_processing_state(ws, "llm", True)
            session.state = await interview_graph.ainvoke(session.state)
            llm_started = False
            await send_processing_state(ws, "llm", False)
            for thinking_step in session.state.get("latest_thinking", []):
                await send_event(
                    ws,
                    "thinking",
                    {
                        "step": thinking_step.get("step", "推理"),
                        "content": thinking_step.get("content", ""),
                    },
                )
            _persist_assistant_turn(session)
            await send_ai_reply(ws, session, session.state.get("last_ai_text", ""))

            if session.state.get("report"):
                _save_report_once(session)
                await send_event(ws, "report", session.state["report"])
            await send_history_summary(ws, session.state.get("role", ROLE_FALLBACK))
        except SFError as exc:
            await send_event(ws, "error", {"code": exc.status_code or 500, "message": exc.message})
        except Exception as exc:
            await send_event(ws, "error", {"code": 500, "message": str(exc)})
        finally:
            if llm_started:
                await send_processing_state(ws, "llm", False)

    async def process_utterance(utterance_id: str, duration_ms: int) -> None:
        asr_started = False
        try:
            if not settings.asr_enabled:
                await send_event(ws, "error", {"code": 400, "message": "ASR disabled. Set ASR_ENABLED=true to enable."})
                return
            if not _audio_provider_ready():
                await send_event(ws, "error", {"code": 401, "message": f"{_audio_provider_label()} credentials missing for ASR."})
                return
            if not session.audio_chunks:
                await send_event(ws, "error", {"code": 400, "message": "no audio received"})
                return

            wav_bytes = wav_bytes_from_base64_chunks(session.audio_chunks, session.sample_rate, session.channels)
            session.audio_chunks = []
            asr_started = True
            await send_processing_state(ws, "asr", True)
            asr_text = await run_asr(
                audio_client,
                _audio_asr_model(),
                wav_bytes,
                settings.qwen_asr_language,
                provider=AUDIO_PROVIDER,
            )
            asr_started = False
            await send_processing_state(ws, "asr", False)
            normalized_asr = _normalize_transcript_text(asr_text)
            if not _is_meaningful_asr_text(normalized_asr, duration_ms):
                await send_event(
                    ws,
                    "asr_ignored",
                    {
                        "text": normalized_asr,
                        "utterance_id": utterance_id,
                        "reason": "noise_or_filler",
                    },
                )
                return
            await process_user_text(normalized_asr, duration_ms=duration_ms, utterance_id=utterance_id)
        except SFError as exc:
            await send_event(ws, "error", {"code": exc.status_code or 500, "message": exc.message})
        except Exception as exc:
            await send_event(ws, "error", {"code": 500, "message": str(exc)})
        finally:
            if asr_started:
                await send_processing_state(ws, "asr", False)

    try:
        while True:
            raw = await ws.receive_text()
            payload = json.loads(raw)
            event = payload.get("event")
            data = payload.get("data", {})

            if event == "client_ready":
                try:
                    incoming_role = data.get("role") or data.get("job") or ROLE_FALLBACK
                    role = KnowledgeBase.normalize_role(str(incoming_role).strip() or ROLE_FALLBACK)
                    input_mode = data.get("input_mode", "text")
                    max_turns = _normalize_max_turns(data.get("max_turns"))
                    resume_context_id = str(data.get("resume_context_id", "")).strip()
                    if resume_context_id:
                        resolved_resume_text = resume_context_store.get_text(resume_context_id)
                        if not resolved_resume_text:
                            raise ValueError("Resume context expired. Please return to the prep page and select a resume again.")
                        resume_text = resolved_resume_text.strip()
                    else:
                        resume_text = str(data.get("resume_text", "")).strip()
                    session.reset(role, input_mode, max_turns)
                    session.state["resume_text"] = resume_text[:12000]
                    session.state["metrics"] = {}
                    await send_processing_state(ws, "llm", True)
                    session.state = await interview_graph.ainvoke(session.state)
                    await send_processing_state(ws, "llm", False)
                    for thinking_step in session.state.get("latest_thinking", []):
                        await send_event(
                            ws,
                            "thinking",
                            {
                                "step": thinking_step.get("step", "推理"),
                                "content": thinking_step.get("content", ""),
                            },
                        )
                    _persist_assistant_turn(session)
                    await send_ai_reply(ws, session, session.state.get("last_ai_text", ""))
                    await send_history_summary(ws, role)
                except SFError as exc:
                    await send_processing_state(ws, "llm", False)
                    await send_event(ws, "error", {"code": exc.status_code or 500, "message": exc.message})
                except Exception as exc:
                    await send_processing_state(ws, "llm", False)
                    await send_event(ws, "error", {"code": 500, "message": str(exc)})
            elif event == "audio_chunk":
                chunk_base64 = data.get("chunk_base64")
                if data.get("sample_rate"):
                    session.sample_rate = int(data.get("sample_rate"))
                if data.get("channels"):
                    session.channels = int(data.get("channels"))
                if chunk_base64:
                    session.audio_chunks.append(decode_pcm16_base64(chunk_base64))
            elif event == "audio_end":
                utterance_id = data.get("utterance_id", "utt-1")
                duration_ms = int(data.get("duration_ms", 0))
                if session.processing_task and not session.processing_task.done():
                    session.audio_chunks = []
                    await send_event(
                        ws,
                        "turn_dropped",
                        {"input_type": "audio", "reason": "busy", "utterance_id": utterance_id},
                    )
                else:
                    session.processing_task = asyncio.create_task(process_utterance(utterance_id, duration_ms))
            elif event == "user_text":
                text = str(data.get("text", ""))
                if session.processing_task and not session.processing_task.done():
                    await send_event(ws, "turn_dropped", {"input_type": "text", "reason": "busy"})
                else:
                    session.processing_task = asyncio.create_task(process_user_text(text))
            elif event == "multimodal_data":
                session.state["metrics"] = {**session.state.get("metrics", {}), **data}
            elif event == "user_interrupt":
                reply_id = session.interrupt_active_reply()
                if session.tts_task and not session.tts_task.done():
                    session.tts_task.cancel()
                if reply_id:
                    await send_event(ws, "assistant_reply_interrupted", {"reply_id": reply_id})
            else:
                await send_event(ws, "error", {"code": 400, "message": f"unknown event: {event}"})
    except WebSocketDisconnect:
        if session.session_id:
            storage.finish_session(session.session_id, _current_overall(session.state))
        return


@app.on_event("shutdown")
async def shutdown_event() -> None:
    if rest_agent is not None:
        await rest_agent.close()
    close_method = getattr(interview_graph, "close", None)
    if callable(close_method):
        await close_method()
    await llm_client.close()
    await audio_client.close()
    if dual_agent_client is not None:
        dual_agent_close = getattr(dual_agent_client, "close", None)
        if callable(dual_agent_close):
            result = dual_agent_close()
            if asyncio.iscoroutine(result):
                await result


def _frontend_missing_page() -> HTMLResponse:
    html = """
    <!doctype html>
    <html lang="zh">
      <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Frontend Not Built</title>
      </head>
      <body style="font-family: Segoe UI, sans-serif; padding: 32px; line-height: 1.6;">
        <h1>前端静态文件不存在</h1>
        <p>当前后端接口可用，但 <code>frontend/dist</code> 目录还没有生成。</p>
        <p>请运行 <code>powershell -ExecutionPolicy Bypass -File .\\scripts\\dev-frontend.ps1 -Build</code> 重新构建前端。</p>
      </body>
    </html>
    """
    return HTMLResponse(content=html, status_code=503)


if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="frontend-assets")


@app.get("/", include_in_schema=False)
async def frontend_index() -> Response:
    if not FRONTEND_DIST.exists():
        return _frontend_missing_page()
    return FileResponse(FRONTEND_DIST / "index.html")


@app.get("/{full_path:path}", include_in_schema=False)
async def frontend_spa(full_path: str) -> Response:
    if full_path.startswith(("api/", "ws/")) or full_path == "health":
        raise HTTPException(status_code=404, detail="not found")

    if not FRONTEND_DIST.exists():
        return _frontend_missing_page()

    candidate = FRONTEND_DIST / full_path
    if candidate.is_file():
        return FileResponse(candidate)
    return FileResponse(FRONTEND_DIST / "index.html")
