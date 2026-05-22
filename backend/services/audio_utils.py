from __future__ import annotations

import base64
import io
import wave
from typing import Tuple


TARGET_SAMPLE_RATE = 16000
TARGET_CHANNELS = 1


def decode_pcm16_base64(data_base64: str) -> bytes:
    return base64.b64decode(data_base64)


def pcm16_to_wav(pcm_bytes: bytes, sample_rate: int = TARGET_SAMPLE_RATE, channels: int = TARGET_CHANNELS) -> bytes:
    wav_buffer = io.BytesIO()
    with wave.open(wav_buffer, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return wav_buffer.getvalue()


def merge_pcm_chunks(chunks: list[bytes]) -> bytes:
    return b"".join(chunks)


def wav_bytes_from_base64_chunks(chunks: list[bytes], sample_rate: int, channels: int) -> bytes:
    pcm_bytes = merge_pcm_chunks(chunks)
    return pcm16_to_wav(pcm_bytes, sample_rate=sample_rate, channels=channels)
