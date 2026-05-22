from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    sf_api_key: str
    sf_api_base: str
    sf_llm_model: str
    sf_llm_timeout_seconds: float
    tavily_api_key: str
    resume_agent_max_tokens: int
    resume_agent_history_turns: int
    qwen_audio_api_key: str
    qwen_audio_compat_base: str
    qwen_audio_http_base: str
    qwen_asr_model: str
    qwen_asr_language: str
    qwen_tts_model: str
    qwen_tts_voice: str
    qwen_tts_language_type: str
    doubao_realtime_app_id: str
    doubao_realtime_access_token: str
    doubao_realtime_secret_key: str
    doubao_realtime_ws_url: str
    doubao_realtime_resource_id: str
    doubao_realtime_app_key: str
    doubao_realtime_model: str
    doubao_realtime_speaker: str
    asr_enabled: bool
    tts_enabled: bool
    max_turns: int
    db_driver: str
    db_path: str
    resume_ocr_provider: str
    resume_ocr_base_url: str
    resume_ocr_api_key: str
    resume_ocr_model: str
    resume_ocr_timeout_ms: int
    resume_analysis_provider: str
    resume_analysis_base_url: str
    resume_analysis_api_key: str
    resume_analysis_model: str
    resume_analysis_temperature: float
    resume_analysis_max_tokens: int
    resume_analysis_use_json_mode: bool
    resume_analysis_use_strict_tools: bool
    resume_prediction_provider: str
    resume_prediction_base_url: str
    resume_prediction_api_key: str
    resume_prediction_model: str
    resume_prediction_temperature: float
    resume_prediction_max_tokens: int
    resume_prediction_use_json_mode: bool
    resume_prediction_use_strict_tools: bool


DEFAULT_SF_API_BASE = "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_SF_LLM_MODEL = "doubao-seed-2-0-mini-260215"
DEFAULT_SF_LLM_TIMEOUT_SECONDS = 60.0
DEFAULT_RESUME_AGENT_MAX_TOKENS = 480
DEFAULT_RESUME_AGENT_HISTORY_TURNS = 6
DEFAULT_QWEN_AUDIO_COMPAT_BASE = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_QWEN_AUDIO_HTTP_BASE = "https://dashscope.aliyuncs.com/api/v1"
DEFAULT_QWEN_ASR_MODEL = "qwen3-asr-flash"
DEFAULT_QWEN_ASR_LANGUAGE = "zh"
DEFAULT_QWEN_TTS_MODEL = "qwen3-tts-flash"
DEFAULT_QWEN_TTS_VOICE = "Cherry"
DEFAULT_QWEN_TTS_LANGUAGE_TYPE = "Chinese"
DEFAULT_DOUBAO_REALTIME_WS_URL = "wss://openspeech.bytedance.com/api/v3/realtime/dialogue"
DEFAULT_DOUBAO_REALTIME_RESOURCE_ID = "volc.speech.dialog"
DEFAULT_DOUBAO_REALTIME_APP_KEY = "PlgvMymc7f3tQnJ6"
DEFAULT_DOUBAO_REALTIME_MODEL = "1.2.1.1"
DEFAULT_DOUBAO_REALTIME_SPEAKER = "zh_female_vv_jupiter_bigtts"
DEFAULT_RESUME_OCR_PROVIDER = "deepseek"
DEFAULT_RESUME_OCR_TIMEOUT_MS = 60000
DEFAULT_RESUME_ANALYSIS_PROVIDER = "deepseek"
DEFAULT_RESUME_ANALYSIS_TEMPERATURE = 0.1
DEFAULT_RESUME_ANALYSIS_MAX_TOKENS = 3000
DEFAULT_RESUME_PREDICTION_PROVIDER = "deepseek"
DEFAULT_RESUME_PREDICTION_TEMPERATURE = 0.2
DEFAULT_RESUME_PREDICTION_MAX_TOKENS = 4000


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _normalize_db_driver(raw_value: str | None) -> str:
    lowered = str(raw_value or "sqlite").strip().lower()
    return "mysql" if lowered == "mysql" else "sqlite"


def load_settings() -> Settings:
    db_path = os.getenv(
        "APP_DB_PATH",
        str(PROJECT_ROOT / "interview_system" / "backend" / "storage" / "interview_demo.sqlite3"),
    ).strip()
    db_driver = _normalize_db_driver(os.getenv("APP_DB_DRIVER"))
    sf_api_key = os.getenv("SF_API_KEY", "").strip() or os.getenv("ARK_API_KEY", "").strip()
    sf_api_base = os.getenv("SF_API_BASE", DEFAULT_SF_API_BASE).strip()
    sf_llm_model = os.getenv("SF_LLM_MODEL", DEFAULT_SF_LLM_MODEL).strip()

    return Settings(
        sf_api_key=sf_api_key,
        sf_api_base=sf_api_base,
        sf_llm_model=sf_llm_model,
        sf_llm_timeout_seconds=max(
            5.0,
            float(os.getenv("SF_LLM_TIMEOUT_SECONDS", str(DEFAULT_SF_LLM_TIMEOUT_SECONDS))),
        ),
        tavily_api_key=os.getenv("TAVILY_API_KEY", "").strip(),
        resume_agent_max_tokens=max(
            160,
            int(os.getenv("RESUME_AGENT_MAX_TOKENS", str(DEFAULT_RESUME_AGENT_MAX_TOKENS))),
        ),
        resume_agent_history_turns=max(
            1,
            int(os.getenv("RESUME_AGENT_HISTORY_TURNS", str(DEFAULT_RESUME_AGENT_HISTORY_TURNS))),
        ),
        qwen_audio_api_key=os.getenv("QWEN_AUDIO_API_KEY", "").strip(),
        qwen_audio_compat_base=os.getenv("QWEN_AUDIO_COMPAT_BASE", DEFAULT_QWEN_AUDIO_COMPAT_BASE).strip(),
        qwen_audio_http_base=os.getenv("QWEN_AUDIO_HTTP_BASE", DEFAULT_QWEN_AUDIO_HTTP_BASE).strip(),
        qwen_asr_model=os.getenv("QWEN_ASR_MODEL", DEFAULT_QWEN_ASR_MODEL).strip(),
        qwen_asr_language=os.getenv("QWEN_ASR_LANGUAGE", DEFAULT_QWEN_ASR_LANGUAGE).strip(),
        qwen_tts_model=os.getenv("QWEN_TTS_MODEL", DEFAULT_QWEN_TTS_MODEL).strip(),
        qwen_tts_voice=os.getenv("QWEN_TTS_VOICE", DEFAULT_QWEN_TTS_VOICE).strip(),
        qwen_tts_language_type=os.getenv("QWEN_TTS_LANGUAGE_TYPE", DEFAULT_QWEN_TTS_LANGUAGE_TYPE).strip(),
        doubao_realtime_app_id=os.getenv("DOUBAO_REALTIME_APP_ID", "").strip(),
        doubao_realtime_access_token=os.getenv("DOUBAO_REALTIME_ACCESS_TOKEN", "").strip(),
        doubao_realtime_secret_key=os.getenv("DOUBAO_REALTIME_SECRET_KEY", "").strip(),
        doubao_realtime_ws_url=os.getenv("DOUBAO_REALTIME_WS_URL", DEFAULT_DOUBAO_REALTIME_WS_URL).strip(),
        doubao_realtime_resource_id=os.getenv(
            "DOUBAO_REALTIME_RESOURCE_ID",
            DEFAULT_DOUBAO_REALTIME_RESOURCE_ID,
        ).strip(),
        doubao_realtime_app_key=os.getenv("DOUBAO_REALTIME_APP_KEY", DEFAULT_DOUBAO_REALTIME_APP_KEY).strip(),
        doubao_realtime_model=os.getenv("DOUBAO_REALTIME_MODEL", DEFAULT_DOUBAO_REALTIME_MODEL).strip(),
        doubao_realtime_speaker=os.getenv("DOUBAO_REALTIME_SPEAKER", DEFAULT_DOUBAO_REALTIME_SPEAKER).strip(),
        asr_enabled=_env_bool("ASR_ENABLED", False),
        tts_enabled=_env_bool("TTS_ENABLED", False),
        max_turns=max(1, int(os.getenv("MAX_TURNS", "3"))),
        db_driver=db_driver,
        db_path=db_path,
        resume_ocr_provider=os.getenv("RESUME_OCR_PROVIDER", DEFAULT_RESUME_OCR_PROVIDER).strip() or DEFAULT_RESUME_OCR_PROVIDER,
        resume_ocr_base_url=os.getenv("RESUME_OCR_BASE_URL", "").strip(),
        resume_ocr_api_key=os.getenv("RESUME_OCR_API_KEY", "").strip() or sf_api_key,
        resume_ocr_model=os.getenv("RESUME_OCR_MODEL", "").strip(),
        resume_ocr_timeout_ms=max(
            5000,
            int(os.getenv("RESUME_OCR_TIMEOUT_MS", str(DEFAULT_RESUME_OCR_TIMEOUT_MS))),
        ),
        resume_analysis_provider=os.getenv(
            "RESUME_ANALYSIS_PROVIDER",
            DEFAULT_RESUME_ANALYSIS_PROVIDER,
        ).strip() or DEFAULT_RESUME_ANALYSIS_PROVIDER,
        resume_analysis_base_url=os.getenv("RESUME_ANALYSIS_BASE_URL", sf_api_base).strip() or sf_api_base,
        resume_analysis_api_key=os.getenv("RESUME_ANALYSIS_API_KEY", "").strip() or sf_api_key,
        resume_analysis_model=os.getenv("RESUME_ANALYSIS_MODEL", sf_llm_model).strip() or sf_llm_model,
        resume_analysis_temperature=float(
            os.getenv("RESUME_ANALYSIS_TEMPERATURE", str(DEFAULT_RESUME_ANALYSIS_TEMPERATURE)),
        ),
        resume_analysis_max_tokens=max(
            800,
            int(os.getenv("RESUME_ANALYSIS_MAX_TOKENS", str(DEFAULT_RESUME_ANALYSIS_MAX_TOKENS))),
        ),
        resume_analysis_use_json_mode=_env_bool("RESUME_ANALYSIS_USE_JSON_MODE", True),
        resume_analysis_use_strict_tools=_env_bool("RESUME_ANALYSIS_USE_STRICT_TOOLS", False),
        resume_prediction_provider=os.getenv(
            "RESUME_PREDICTION_PROVIDER",
            DEFAULT_RESUME_PREDICTION_PROVIDER,
        ).strip() or DEFAULT_RESUME_PREDICTION_PROVIDER,
        resume_prediction_base_url=os.getenv("RESUME_PREDICTION_BASE_URL", sf_api_base).strip() or sf_api_base,
        resume_prediction_api_key=os.getenv("RESUME_PREDICTION_API_KEY", "").strip() or sf_api_key,
        resume_prediction_model=os.getenv("RESUME_PREDICTION_MODEL", sf_llm_model).strip() or sf_llm_model,
        resume_prediction_temperature=float(
            os.getenv("RESUME_PREDICTION_TEMPERATURE", str(DEFAULT_RESUME_PREDICTION_TEMPERATURE)),
        ),
        resume_prediction_max_tokens=max(
            1000,
            int(os.getenv("RESUME_PREDICTION_MAX_TOKENS", str(DEFAULT_RESUME_PREDICTION_MAX_TOKENS))),
        ),
        resume_prediction_use_json_mode=_env_bool("RESUME_PREDICTION_USE_JSON_MODE", True),
        resume_prediction_use_strict_tools=_env_bool("RESUME_PREDICTION_USE_STRICT_TOOLS", False),
    )
