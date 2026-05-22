from __future__ import annotations

from backend.doubao_audio_client import DoubaoAudioClient
from backend.qwen_audio_client import QwenAudioClient


async def run_tts(
    client: QwenAudioClient | DoubaoAudioClient,
    model: str,
    text: str,
    voice: str | None = None,
    language_type: str | None = None,
    *,
    provider: str = "qwen",
    speaker: str | None = None,
) -> bytes:
    active_provider = provider.strip().lower()
    if isinstance(client, DoubaoAudioClient) or active_provider == "doubao":
        audio_bytes, _mime_type = await client.text_to_speech(
            model=model,
            text=text,
            voice=voice or "",
            language_type=language_type or "Chinese",
            speaker=speaker,
        )
        return audio_bytes
    return await client.text_to_speech(
        model=model,
        text=text,
        voice=voice or "Cherry",
        language_type=language_type or "Chinese",
    )
