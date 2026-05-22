from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, List, Protocol

from .interview_prediction_types import OcrExtractionResult, normalize_string_list, normalize_text
from .resume_agent import _extract_chat_text, _extract_json_object, _is_json_mode_not_supported_error

try:
    from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI
except ImportError:  # pragma: no cover
    AsyncOpenAI = None  # type: ignore[assignment]
    APIConnectionError = APIStatusError = APITimeoutError = Exception  # type: ignore[misc,assignment]


class ResumeOcrProvider(Protocol):
    async def extract_resume_text(
        self,
        *,
        file_name: str,
        content_type: str,
        file_bytes: bytes,
        page_images: List[str],
    ) -> OcrExtractionResult:
        ...


@dataclass(frozen=True)
class OcrRuntimeConfig:
    provider: str
    base_url: str
    api_key: str
    model: str
    timeout_ms: int


class MockOcrProvider:
    async def extract_resume_text(
        self,
        *,
        file_name: str,
        content_type: str,
        file_bytes: bytes,
        page_images: List[str],
    ) -> OcrExtractionResult:
        _ = (file_name, content_type, file_bytes, page_images)
        return {
            "success": True,
            "text": "Mock OCR extracted text.",
            "pages": max(1, len(page_images)),
            "blocks": [{"page": 1, "text": "Mock OCR extracted text.", "confidence": 0.99}],
            "warnings": ["当前使用的是 Mock OCR provider。"],
        }


class FutureOcrProvider:
    async def extract_resume_text(
        self,
        *,
        file_name: str,
        content_type: str,
        file_bytes: bytes,
        page_images: List[str],
    ) -> OcrExtractionResult:
        _ = (file_name, content_type, file_bytes, page_images)
        raise RuntimeError("Future OCR provider is reserved but not implemented yet.")


class DeepSeekOcrProvider:
    def __init__(self, config: OcrRuntimeConfig) -> None:
        self._config = config
        if AsyncOpenAI is None:
            self._client = None
        elif config.api_key and config.base_url:
            self._client = AsyncOpenAI(
                api_key=config.api_key,
                base_url=config.base_url,
                timeout=max(10.0, config.timeout_ms / 1000.0),
            )
        else:
            self._client = None

    async def extract_resume_text(
        self,
        *,
        file_name: str,
        content_type: str,
        file_bytes: bytes,
        page_images: List[str],
    ) -> OcrExtractionResult:
        _ = (content_type, file_bytes)
        if self._client is None:
            raise RuntimeError("OCR provider is not configured. Please check RESUME_OCR_BASE_URL / API_KEY / MODEL.")
        if not self._config.model:
            raise RuntimeError("OCR model is missing. Please configure RESUME_OCR_MODEL.")
        if not page_images:
            raise RuntimeError(f"OCR fallback could not prepare page images for '{file_name}'.")

        prompt = (
            "你是简历 OCR 提取器。请阅读输入的简历页面图片，只输出 JSON。\n"
            "不要总结，不要解释，不要补写不存在的内容。\n"
            "输出结构:\n"
            "{\n"
            '  "text": string,\n'
            '  "blocks": [{"page": number, "text": string, "confidence": number}],\n'
            '  "warnings": string[]\n'
            "}\n"
            "要求:\n"
            "1. 尽量按页面顺序还原简历文本。\n"
            "2. 如果局部不清晰，可以在 warnings 里说明。\n"
            "3. 只提取文字，不要评论。"
        )

        content: List[dict[str, Any]] = [{"type": "text", "text": prompt}]
        for encoded_image in page_images[:8]:
            content.append(
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{encoded_image}",
                    },
                }
            )

        request_kwargs = {
            "model": self._config.model,
            "messages": [
                {"role": "system", "content": "你是受控的简历 OCR 结构化提取器，只输出 JSON。"},
                {"role": "user", "content": content},
            ],
            "temperature": 0.01,
            "max_tokens": 3000,
            "response_format": {"type": "json_object"},
        }

        last_error: Exception | None = None
        for attempt in range(2):
            try:
                response = await self._client.chat.completions.create(**request_kwargs)
                parsed = _extract_json_object(_extract_chat_text(response))
                blocks_source = parsed.get("blocks") if isinstance(parsed.get("blocks"), list) else []
                blocks = []
                for block in blocks_source:
                    if not isinstance(block, dict):
                        continue
                    block_text = str(block.get("text") or "").strip()
                    if not block_text:
                        continue
                    entry: dict[str, Any] = {"text": block_text}
                    page = block.get("page")
                    if isinstance(page, int) and page > 0:
                        entry["page"] = page
                    confidence = block.get("confidence")
                    if isinstance(confidence, (float, int)):
                        entry["confidence"] = float(confidence)
                    blocks.append(entry)
                normalized_text = str(parsed.get("text") or "").replace("\r\n", "\n").strip()
                if not normalized_text and blocks:
                    normalized_text = "\n\n".join(block["text"] for block in blocks if block.get("text"))
                return {
                    "success": bool(normalized_text),
                    "text": normalized_text,
                    "pages": len(page_images),
                    "blocks": blocks,
                    "warnings": normalize_string_list(parsed.get("warnings"), limit=8),
                }
            except (APITimeoutError, APIConnectionError, APIStatusError):
                raise
            except Exception as exc:
                last_error = exc
                if attempt == 0 and _is_json_mode_not_supported_error(exc):
                    request_kwargs.pop("response_format", None)
                    continue
                if attempt == 0:
                    await asyncio.sleep(0.3)

        error_name = type(last_error).__name__ if last_error else "UnknownError"
        error_detail = str(last_error).strip() if last_error else ""
        raise RuntimeError(f"OCR provider failed ({error_name}): {error_detail}".strip())


def build_resume_ocr_provider(config: OcrRuntimeConfig) -> ResumeOcrProvider:
    provider_name = normalize_text(config.provider).lower() or "deepseek"
    if provider_name == "mock":
        return MockOcrProvider()
    if provider_name == "future":
        return FutureOcrProvider()
    if provider_name == "deepseek":
        return DeepSeekOcrProvider(config)
    raise RuntimeError(f"Unsupported OCR provider: {config.provider}")
