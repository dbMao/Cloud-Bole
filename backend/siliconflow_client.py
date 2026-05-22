from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, AsyncIterator, Dict, Optional
import httpx


@dataclass
class SFError(Exception):
    message: str
    status_code: int | None = None
    payload: Optional[Dict[str, Any]] = None


class SiliconFlowClient:
    def __init__(self, api_key: str, api_base: str) -> None:
        self._api_key = api_key.strip()
        self._api_base = api_base.rstrip("/")
        self._headers = {"Authorization": f"Bearer {self._api_key}"} if self._api_key else {}
        self._client = httpx.AsyncClient(timeout=httpx.Timeout(60.0))

    async def close(self) -> None:
        await self._client.aclose()

    async def text_generation(
        self,
        model: str,
        prompt: str,
        *,
        system_prompt: str | None = None,
        max_tokens: int = 480,
        temperature: float = 0.85,
        top_p: float = 0.9,
        presence_penalty: float = 0.2,
        frequency_penalty: float = 0.15,
    ) -> str:
        if not self._api_key:
            raise SFError(message="SF_API_KEY is empty", status_code=401)

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                    or "You are a professional Chinese technical interviewer. Respond naturally, ask follow-up questions, avoid template-like phrasing, and never mention that you are a model.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "top_p": top_p,
            "presence_penalty": presence_penalty,
            "frequency_penalty": frequency_penalty,
            "max_tokens": max_tokens,
        }
        url = f"{self._api_base}/chat/completions"
        resp = await self._client.post(url, headers=self._headers, json=payload)
        if resp.status_code >= 400:
            await self._raise_sf_error(resp)
        data = resp.json()
        content = self._extract_text_content(data)
        if not content:
            raise SFError(message="LLM provider returned empty model content", status_code=502, payload=data)
        return content

    async def text_generation_stream(
        self,
        model: str,
        prompt: str,
        *,
        system_prompt: str | None = None,
        max_tokens: int = 480,
        temperature: float = 0.85,
        top_p: float = 0.9,
        presence_penalty: float = 0.2,
        frequency_penalty: float = 0.15,
    ) -> AsyncIterator[str]:
        if not self._api_key:
            raise SFError(message="SF_API_KEY is empty", status_code=401)

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                    or "You are a professional Chinese technical interviewer. Respond naturally, ask follow-up questions, avoid template-like phrasing, and never mention that you are a model.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "top_p": top_p,
            "presence_penalty": presence_penalty,
            "frequency_penalty": frequency_penalty,
            "max_tokens": max_tokens,
            "stream": True,
        }
        url = f"{self._api_base}/chat/completions"

        async with self._client.stream("POST", url, headers=self._headers, json=payload) as resp:
            if resp.status_code >= 400:
                raw = await resp.aread()
                try:
                    error_payload = json.loads(raw.decode("utf-8"))
                except Exception:
                    error_payload = {"raw": raw.decode("utf-8", errors="ignore")}
                message = error_payload.get("error") if isinstance(error_payload, dict) else None
                if not message:
                    message = f"OpenAI-compatible request failed with status {resp.status_code}"
                raise SFError(message=message, status_code=resp.status_code, payload=error_payload)

            async for line in resp.aiter_lines():
                if not line:
                    continue
                line = line.strip()
                if not line or not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    payload = json.loads(data)
                except Exception:
                    continue
                chunk = self._extract_stream_text_content(payload)
                if chunk:
                    yield chunk

    async def speech_to_text(self, model: str, wav_bytes: bytes) -> str:
        if not self._api_key:
            raise SFError(message="SF_API_KEY is empty", status_code=401)
        url = f"{self._api_base}/audio/transcriptions"
        files = {
            "file": ("audio.wav", wav_bytes, "audio/wav"),
        }
        data = {
            "model": model,
        }
        resp = await self._client.post(url, headers=self._headers, files=files, data=data)
        if resp.status_code >= 400:
            await self._raise_sf_error(resp)
        payload = resp.json()
        if isinstance(payload, dict) and "text" in payload:
            return payload["text"]
        return ""

    async def text_to_speech(
        self,
        model: str,
        text: str,
        voice: Optional[str] = None,
        response_format: Optional[str] = None,
        sample_rate: Optional[int] = None,
    ) -> bytes:
        if not self._api_key:
            raise SFError(message="SF_API_KEY is empty", status_code=401)
        url = f"{self._api_base}/audio/speech"

        voice_payload = None
        if voice:
            voice_payload = voice if ":" in voice else f"{model}:{voice}"

        payload: Dict[str, Any] = {
            "model": model,
            "input": text,
        }
        if voice_payload:
            payload["voice"] = voice_payload
        if response_format:
            payload["response_format"] = response_format
        if sample_rate:
            payload["sample_rate"] = sample_rate

        resp = await self._client.post(url, headers=self._headers, json=payload)
        if resp.status_code >= 400:
            await self._raise_sf_error(resp)
        return resp.content

    async def _raise_sf_error(self, resp: httpx.Response) -> None:
        try:
            payload = resp.json()
        except Exception:
            payload = {"raw": resp.text}
        message = payload.get("error") if isinstance(payload, dict) else None
        if not message:
            message = f"OpenAI-compatible request failed with status {resp.status_code}"
        raise SFError(message=message, status_code=resp.status_code, payload=payload)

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
                elif isinstance(item, dict):
                    text = item.get("text") or item.get("content")
                    if isinstance(text, str):
                        parts.append(text)
            return " ".join(part.strip() for part in parts if part.strip()).strip()

        delta = choice.get("delta", {})
        if isinstance(delta, dict):
            delta_content = delta.get("content")
            if isinstance(delta_content, str):
                return delta_content.strip()

        return ""

    def _extract_stream_text_content(self, payload: Dict[str, Any]) -> str:
        try:
            choice = payload["choices"][0]
        except Exception:
            return ""

        delta = choice.get("delta", {})
        if isinstance(delta, dict):
            delta_content = delta.get("content")
            if isinstance(delta_content, str):
                return delta_content

        message = choice.get("message", {})
        content = message.get("content")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    text = item.get("text") or item.get("content")
                    if isinstance(text, str):
                        parts.append(text)
            return "".join(parts)

        return ""
