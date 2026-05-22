from __future__ import annotations

import base64
from typing import Any, Dict, Optional

import httpx

from backend.siliconflow_client import SFError


class QwenAudioClient:
    def __init__(self, api_key: str, compat_base: str, http_base: str) -> None:
        self._api_key = api_key.strip()
        self._compat_base = compat_base.rstrip("/")
        self._http_base = http_base.rstrip("/")
        self._headers = {"Authorization": f"Bearer {self._api_key}"} if self._api_key else {}
        self._client = httpx.AsyncClient(timeout=httpx.Timeout(60.0))

    async def close(self) -> None:
        await self._client.aclose()

    async def speech_to_text(
        self,
        model: str,
        wav_bytes: bytes,
        language: str = "zh",
        mime_type: str = "audio/wav",
    ) -> str:
        if not self._api_key:
            raise SFError(message="QWEN_AUDIO_API_KEY is empty", status_code=401)

        normalized_mime = mime_type.strip() or "audio/wav"
        data_uri = f"data:{normalized_mime};base64," + base64.b64encode(wav_bytes).decode("utf-8")
        payload: Dict[str, Any] = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_audio",
                            "input_audio": {
                                "data": data_uri,
                            },
                        }
                    ],
                }
            ],
            "stream": False,
            "asr_options": {
                "language": language,
                "enable_itn": False,
            },
        }

        resp = await self._client.post(
            f"{self._compat_base}/chat/completions",
            headers={**self._headers, "Content-Type": "application/json"},
            json=payload,
        )
        if resp.status_code >= 400:
            await self._raise_error(resp, "Qwen ASR request failed")

        payload = resp.json()
        text = self._extract_text_content(payload)
        if not text:
            raise SFError(message="Qwen ASR returned empty text", status_code=502, payload=payload)
        return text

    async def text_to_speech(
        self,
        model: str,
        text: str,
        voice: str = "Cherry",
        language_type: str = "Chinese",
    ) -> bytes:
        if not self._api_key:
            raise SFError(message="QWEN_AUDIO_API_KEY is empty", status_code=401)

        payload: Dict[str, Any] = {
            "model": model,
            "input": {
                "text": text,
                "voice": voice,
                "language_type": language_type,
            },
        }

        resp = await self._client.post(
            f"{self._http_base}/services/aigc/multimodal-generation/generation",
            headers={**self._headers, "Content-Type": "application/json"},
            json=payload,
        )
        if resp.status_code >= 400:
            await self._raise_error(resp, "Qwen TTS request failed")

        payload = resp.json()
        audio_url = self._extract_audio_url(payload)
        if not audio_url:
            raise SFError(message="Qwen TTS returned no audio url", status_code=502, payload=payload)

        audio_resp = await self._client.get(audio_url)
        if audio_resp.status_code >= 400:
            raise SFError(
                message=f"Qwen TTS audio download failed with status {audio_resp.status_code}",
                status_code=audio_resp.status_code,
                payload={"url": audio_url},
            )
        return audio_resp.content

    async def _raise_error(self, resp: httpx.Response, fallback_message: str) -> None:
        try:
            payload = resp.json()
        except Exception:
            payload = {"raw": resp.text}

        message = None
        if isinstance(payload, dict):
            error = payload.get("error")
            if isinstance(error, dict):
                message = error.get("message") or error.get("code")
            elif isinstance(error, str):
                message = error
            message = message or payload.get("message")

        raise SFError(
            message=message or f"{fallback_message} with status {resp.status_code}",
            status_code=resp.status_code,
            payload=payload if isinstance(payload, dict) else {"raw": str(payload)},
        )

    def _extract_text_content(self, payload: Dict[str, Any]) -> str:
        try:
            choice = payload["choices"][0]
        except Exception:
            return ""

        message = choice.get("message", {})
        content = message.get("content")
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                    continue
                if not isinstance(item, dict):
                    continue
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
                    continue
                if item.get("type") == "output_text":
                    nested_text = item.get("output_text")
                    if isinstance(nested_text, str):
                        parts.append(nested_text)
            return " ".join(part.strip() for part in parts if part.strip()).strip()
        return ""

    def _extract_audio_url(self, payload: Dict[str, Any]) -> Optional[str]:
        output = payload.get("output", {})
        if isinstance(output, dict):
            audio = output.get("audio", {})
            if isinstance(audio, dict):
                url = audio.get("url")
                if isinstance(url, str) and url.strip():
                    return url.strip()
        return None
