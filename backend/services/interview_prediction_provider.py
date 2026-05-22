from __future__ import annotations

import asyncio
import json
import logging
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Protocol

from .interview_prediction_types import (
    OcrExtractionResult,
    PredictionConfig,
    PredictedInterviewQuestion,
    PredictionDifficulty,
    ResumeAnalysisInput,
    ResumeAnalysisResult,
    ResumeSource,
    allocate_question_counts,
    normalize_analysis_result,
    normalize_questions,
    normalize_text,
)
from .resume_agent import _extract_chat_text, _extract_json_object, _is_json_mode_not_supported_error
from .resume_analysis_prompt_builder import build_resume_analysis_system_prompt, build_resume_analysis_user_prompt
from .resume_question_prompt_builder import (
    build_question_generation_system_prompt,
    build_question_generation_user_prompt,
)

try:
    from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI
except ImportError:  # pragma: no cover
    AsyncOpenAI = None  # type: ignore[assignment]
    APIConnectionError = APIStatusError = APITimeoutError = Exception  # type: ignore[misc,assignment]


logger = logging.getLogger(__name__)


class InterviewPredictionProvider(Protocol):
    async def analyze_resume(
        self,
        resume_input: ResumeAnalysisInput,
        config: PredictionConfig,
    ) -> ResumeAnalysisResult:
        ...

    async def generate_questions(
        self,
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> List[PredictedInterviewQuestion]:
        ...


@dataclass(frozen=True)
class PredictionRuntimeConfig:
    provider: str
    base_url: str
    api_key: str
    model: str
    temperature: float
    max_tokens: int
    use_json_mode: bool
    use_strict_tools: bool
    timeout_seconds: float


ANALYSIS_TOOL_SCHEMA: Dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "submit_resume_analysis",
        "description": "Submit structured resume analysis.",
        "parameters": {
            "type": "object",
            "properties": {
                "profileSummary": {"type": "string"},
                "strengths": {"type": "array", "items": {"type": "string"}},
                "risks": {"type": "array", "items": {"type": "string"}},
                "coreTechStack": {"type": "array", "items": {"type": "string"}},
                "interviewPredictionPlan": {
                    "type": "object",
                    "properties": {
                        "projectCount": {"type": "number"},
                        "skillCount": {"type": "number"},
                        "internshipCount": {"type": "number"},
                        "riskCount": {"type": "number"},
                        "behavioralCount": {"type": "number"},
                    },
                    "required": [
                        "projectCount",
                        "skillCount",
                        "internshipCount",
                        "riskCount",
                        "behavioralCount",
                    ],
                    "additionalProperties": False,
                },
            },
            "required": [
                "profileSummary",
                "strengths",
                "risks",
                "coreTechStack",
                "interviewPredictionPlan",
            ],
            "additionalProperties": False,
        },
    },
}

QUESTION_TOOL_SCHEMA: Dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "submit_predicted_questions",
        "description": "Submit structured interview prediction questions.",
        "parameters": {
            "type": "object",
            "properties": {
                "questions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "category": {"type": "string"},
                            "question": {"type": "string"},
                            "whyThisQuestion": {"type": "string"},
                            "sourceSections": {"type": "array", "items": {"type": "string"}},
                            "sourceEvidence": {"type": "array", "items": {"type": "string"}},
                            "referenceAnswer": {"type": "string"},
                            "bonusPoints": {"type": "array", "items": {"type": "string"}},
                            "followUps": {"type": "array", "items": {"type": "string"}},
                            "tags": {"type": "array", "items": {"type": "string"}},
                        },
                        "required": [
                            "category",
                            "question",
                            "whyThisQuestion",
                            "sourceSections",
                            "sourceEvidence",
                            "referenceAnswer",
                            "bonusPoints",
                            "followUps",
                            "tags",
                        ],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["questions"],
            "additionalProperties": False,
        },
    },
}


class MockPredictionProvider:
    async def analyze_resume(
        self,
        resume_input: ResumeAnalysisInput,
        config: PredictionConfig,
    ) -> ResumeAnalysisResult:
        structured = resume_input.get("structuredResume") or {}
        raw_text = normalize_text(resume_input.get("rawText"))
        tech_stack: list[str] = []
        for item in structured.get("skills", []) if isinstance(structured.get("skills"), list) else []:
            if isinstance(item, dict):
                name = normalize_text(item.get("name") or item.get("label"))
            else:
                name = normalize_text(item)
            if name and name not in tech_stack:
                tech_stack.append(name)
        if not tech_stack and raw_text:
            for token in ("Python", "Java", "Vue", "React", "MySQL", "Redis", "Docker", "Linux"):
                if token.lower() in raw_text.lower():
                    tech_stack.append(token)
        return normalize_analysis_result(
            {
                "profileSummary": f"候选人目标岗位为 {config['targetRole']}，简历材料可用于生成针对性押题。",
                "strengths": [
                    "具备可展开的项目与技能材料",
                    "可围绕简历里的真实经历进行项目和技术追问",
                ],
                "risks": ["部分结果描述可能偏短，面试时容易被要求补充细节。"],
                "coreTechStack": tech_stack[:8],
                "interviewPredictionPlan": allocate_question_counts(config["questionCount"]),
            },
            fallback_question_count=config["questionCount"],
        )

    async def generate_questions(
        self,
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> List[PredictedInterviewQuestion]:
        source = resume_input.get("source", "resume_library")
        resume_id = normalize_text(resume_input.get("resumeId"))
        role = config["targetRole"]
        difficulty = config["difficulty"]
        questions = [
            {
                "id": f"mock_project_{uuid.uuid4().hex[:8]}",
                "resumeId": resume_id,
                "source": source,
                "targetRole": role,
                "category": "project",
                "difficulty": difficulty,
                "question": "请你挑一段最能代表自己的项目经历，按背景、职责、关键实现和结果完整介绍一下。",
                "whyThisQuestion": "简历里有项目经历，这是最常见的深挖起点。",
                "sourceSections": ["projects"],
                "sourceEvidence": ["项目经历模块存在可展开内容"],
                "referenceAnswer": "先交代项目目标和你的角色，再讲负责的模块、技术选型、关键难点、你实际做的事情以及结果。",
                "bonusPoints": ["补充权衡过程", "说明线上问题排查经历"],
                "followUps": ["这个方案为什么这样设计？", "如果重做一次你会怎么优化？"],
                "tags": ["项目深挖", role],
            },
            {
                "id": f"mock_skill_{uuid.uuid4().hex[:8]}",
                "resumeId": resume_id,
                "source": source,
                "targetRole": role,
                "category": "skill",
                "difficulty": difficulty,
                "question": "简历里提到的核心技术栈中，你最熟的一项是什么？请讲讲在真实场景里怎么用。",
                "whyThisQuestion": "面试官通常会先从简历里最核心的技能追问真实使用深度。",
                "sourceSections": ["skills"],
                "sourceEvidence": analysis["coreTechStack"][:2] or ["技能模块"],
                "referenceAnswer": "先明确技术栈，再说你在哪个项目或实习场景中使用过、解决过什么问题、踩过什么坑。",
                "bonusPoints": ["说出与业务场景的关系", "说明常见 trade-off"],
                "followUps": ["如果流量上来会有哪些风险？", "有没有遇到过排查困难的情况？"],
                "tags": ["技能追问", role],
            },
        ]
        return questions[: config["questionCount"]]


class FuturePredictionProvider:
    async def analyze_resume(
        self,
        resume_input: ResumeAnalysisInput,
        config: PredictionConfig,
    ) -> ResumeAnalysisResult:
        _ = (resume_input, config)
        raise RuntimeError("Future prediction provider is reserved but not implemented yet.")

    async def generate_questions(
        self,
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> List[PredictedInterviewQuestion]:
        _ = (resume_input, analysis, config)
        raise RuntimeError("Future prediction provider is reserved but not implemented yet.")


class DeepSeekInterviewPredictionProvider:
    def __init__(self, config: PredictionRuntimeConfig) -> None:
        self._config = config
        if AsyncOpenAI is None:
            self._client = None
        elif config.api_key and config.base_url:
            self._client = AsyncOpenAI(
                api_key=config.api_key,
                base_url=config.base_url,
                timeout=max(10.0, config.timeout_seconds),
            )
        else:
            self._client = None

    async def analyze_resume(
        self,
        resume_input: ResumeAnalysisInput,
        config: PredictionConfig,
    ) -> ResumeAnalysisResult:
        parsed = await self._call_structured_json(
            messages=[
                {"role": "system", "content": build_resume_analysis_system_prompt()},
                {"role": "user", "content": build_resume_analysis_user_prompt(resume_input, config)},
            ],
            tool_schema=ANALYSIS_TOOL_SCHEMA,
        )
        return normalize_analysis_result(parsed, fallback_question_count=config["questionCount"])

    async def generate_questions(
        self,
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> List[PredictedInterviewQuestion]:
        parsed = await self._call_structured_json(
            messages=[
                {"role": "system", "content": build_question_generation_system_prompt()},
                {"role": "user", "content": build_question_generation_user_prompt(resume_input, analysis, config)},
            ],
            tool_schema=QUESTION_TOOL_SCHEMA,
        )
        return normalize_questions(
            parsed.get("questions"),
            resume_id=normalize_text(resume_input.get("resumeId")),
            source=resume_input.get("source", "resume_library"),  # type: ignore[arg-type]
            target_role=config["targetRole"],
            difficulty=config["difficulty"],
            limit=config["questionCount"],
        )

    async def _call_structured_json(
        self,
        *,
        messages: List[Dict[str, Any]],
        tool_schema: Dict[str, Any],
    ) -> Dict[str, Any]:
        if self._client is None:
            raise RuntimeError("Prediction provider is not configured. Please check API key / base URL / model.")
        if not self._config.model:
            raise RuntimeError("Prediction model is missing.")

        request_kwargs: Dict[str, Any] = {
            "model": self._config.model,
            "messages": messages,
            "temperature": self._config.temperature,
            "max_tokens": self._config.max_tokens,
        }

        if self._config.use_strict_tools:
            request_kwargs["tools"] = [tool_schema]
            request_kwargs["tool_choice"] = {"type": "function", "function": {"name": tool_schema["function"]["name"]}}
        elif self._config.use_json_mode:
            request_kwargs["response_format"] = {"type": "json_object"}

        last_error: Exception | None = None
        for attempt in range(2):
            try:
                logger.debug(
                    "Interview prediction model request start model=%s max_tokens=%s temperature=%s use_json_mode=%s use_strict_tools=%s attempt=%s",
                    self._config.model,
                    self._config.max_tokens,
                    self._config.temperature,
                    self._config.use_json_mode,
                    self._config.use_strict_tools,
                    attempt + 1,
                )
                response = await self._client.chat.completions.create(**request_kwargs)
                tool_calls = getattr(response.choices[0].message, "tool_calls", None)
                if tool_calls:
                    arguments = getattr(tool_calls[0].function, "arguments", "") or "{}"
                    logger.debug(
                        "Interview prediction model response tool_call arguments_length=%s",
                        len(arguments),
                    )
                    return json.loads(arguments)
                response_text = _extract_chat_text(response)
                logger.debug(
                    "Interview prediction model response content_length=%s",
                    len(response_text or ""),
                )
                return _extract_json_object(response_text)
            except (APITimeoutError, APIConnectionError, APIStatusError):
                raise
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "Interview prediction model parse/runtime error attempt=%s error_type=%s error=%s",
                    attempt + 1,
                    type(exc).__name__,
                    exc,
                )
                if attempt == 0 and self._config.use_json_mode and _is_json_mode_not_supported_error(exc):
                    request_kwargs.pop("response_format", None)
                    continue
                if attempt == 0:
                    await asyncio.sleep(0.4)

        error_name = type(last_error).__name__ if last_error else "UnknownError"
        error_detail = str(last_error).strip() if last_error else ""
        raise RuntimeError(f"Prediction provider failed ({error_name}): {error_detail}".strip())


def build_interview_prediction_provider(config: PredictionRuntimeConfig) -> InterviewPredictionProvider:
    provider_name = normalize_text(config.provider).lower() or "deepseek"
    if provider_name == "mock":
        return MockPredictionProvider()
    if provider_name == "future":
        return FuturePredictionProvider()
    if provider_name == "deepseek":
        return DeepSeekInterviewPredictionProvider(config)
    raise RuntimeError(f"Unsupported prediction provider: {config.provider}")
