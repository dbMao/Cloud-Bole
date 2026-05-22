from __future__ import annotations

from backend.doubao_audio_client import DoubaoAudioClient
from backend.qwen_audio_client import QwenAudioClient


async def run_asr(
    client: QwenAudioClient | DoubaoAudioClient,
    model: str,
    wav_bytes: bytes,
    language: str = "zh",
    mime_type: str = "audio/wav",
    *,
    provider: str = "qwen",
    sample_rate: int = 16000,
    channels: int = 1,
) -> str:
    active_provider = provider.strip().lower()
    if isinstance(client, DoubaoAudioClient) or active_provider == "doubao":
        return await client.speech_to_text(
            model=model,
            wav_bytes=wav_bytes,
            language=language,
            mime_type=mime_type,
            sample_rate=sample_rate,
            channels=channels,
        )
    return await client.speech_to_text(
        model=model,
        wav_bytes=wav_bytes,
        language=language,
        mime_type=mime_type,
    )
