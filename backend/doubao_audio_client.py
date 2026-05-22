from __future__ import annotations

import wave
from io import BytesIO
from typing import Any, Optional

from backend.doubao_realtime_client import DoubaoRealtimeClient, RealtimeStreamSession
from backend.siliconflow_client import SFError


class DoubaoAudioClient:
    """
    Thin wrapper around DoubaoRealtimeClient used by interview runtime.
    """

    def __init__(
        self,
        *,
        app_id: str,
        access_token: str,
        secret_key: str,
        ws_url: str,
        resource_id: str,
        app_key: str,
        model: str,
        speaker: str,
    ) -> None:
        self._default_model = (model or "").strip()
        self._default_speaker = (speaker or "").strip()
        self._client = DoubaoRealtimeClient(
            app_id=app_id,
            access_token=access_token,
            secret_key=secret_key,
            ws_url=ws_url,
            resource_id=resource_id,
            app_key=app_key,
            model=self._default_model,
            speaker=self._default_speaker,
        )

    async def close(self) -> None:
        await self._client.close()

    def is_configured(self) -> bool:
        return self._client.is_configured()

    async def open_stream_session(
        self,
        *,
        model: Optional[str] = None,
        speaker: Optional[str] = None,
        input_mod: str = "push_to_talk",
        sample_rate: int = 16000,
        channels: int = 1,
        bot_name: Optional[str] = None,
        system_role: Optional[str] = None,
        speaking_style: Optional[str] = None,
    ) -> RealtimeStreamSession:
        return await self._client.open_stream_session(
            model=model,
            speaker=speaker,
            input_mod=input_mod,
            sample_rate=sample_rate,
            channels=channels,
            bot_name=bot_name,
            system_role=system_role,
            speaking_style=speaking_style,
        )

    async def close_stream_session(self, session: RealtimeStreamSession) -> None:
        await self._client.close_stream_session(session)

    async def stream_send_audio_chunk(self, session: RealtimeStreamSession, audio_chunk: bytes) -> None:
        await self._client.stream_send_audio_chunk(session, audio_chunk)

    async def stream_end_asr(self, session: RealtimeStreamSession) -> None:
        await self._client.stream_end_asr(session)

    async def stream_chat_tts_text(self, session: RealtimeStreamSession, text: str) -> None:
        await self._client.stream_chat_tts_text(session, text)

    async def stream_chat_text_query(self, session: RealtimeStreamSession, text: str) -> None:
        await self._client.stream_chat_text_query(session, text)

    async def stream_client_interrupt(self, session: RealtimeStreamSession) -> None:
        await self._client.stream_client_interrupt(session)

    async def stream_recv(self, session: RealtimeStreamSession, timeout: float = 60.0) -> Any:
        return await self._client.stream_recv(session, timeout=timeout)

    @staticmethod
    def extract_asr_text(payload: dict[str, Any]) -> str:
        return DoubaoRealtimeClient.extract_asr_text(payload)

    async def speech_to_text(
        self,
        model: str,
        wav_bytes: bytes,
        language: str = "zh",
        mime_type: str = "audio/wav",
        *,
        sample_rate: Optional[int] = None,
        channels: Optional[int] = None,
        pcm_bytes: Optional[bytes] = None,
    ) -> str:
        del language
        runtime_model = (model or self._default_model).strip() or self._default_model
        if pcm_bytes is None:
            pcm_bytes, resolved_sample_rate, resolved_channels = self._to_pcm16(
                wav_bytes,
                mime_type=mime_type,
                sample_rate=sample_rate,
                channels=channels,
            )
        else:
            resolved_sample_rate = int(sample_rate or 16000)
            resolved_channels = int(channels or 1)

        return await self._client.speech_to_text(
            pcm_bytes=pcm_bytes,
            sample_rate=resolved_sample_rate,
            channels=resolved_channels,
            model=runtime_model,
        )

    async def text_to_speech(
        self,
        model: str,
        text: str,
        voice: str = "",
        language_type: str = "Chinese",
        *,
        speaker: Optional[str] = None,
    ) -> tuple[bytes, str]:
        del language_type
        runtime_model = (model or self._default_model).strip() or self._default_model
        runtime_speaker = (speaker or voice or "").strip() or self._default_speaker
        audio_bytes, mime_type = await self._client.text_to_speech(
            text=text,
            model=runtime_model,
            speaker=runtime_speaker,
        )
        return audio_bytes, mime_type

    @staticmethod
    def _to_pcm16(
        raw_audio: bytes,
        *,
        mime_type: str,
        sample_rate: Optional[int],
        channels: Optional[int],
    ) -> tuple[bytes, int, int]:
        if not raw_audio:
            raise SFError(message="ASR audio bytes are empty.", status_code=400)

        normalized_mime = (mime_type or "").strip().lower()
        looks_like_wav = raw_audio.startswith(b"RIFF") or "wav" in normalized_mime
        if looks_like_wav:
            with wave.open(BytesIO(raw_audio), "rb") as wav_file:
                if wav_file.getsampwidth() != 2:
                    raise SFError(
                        message="Only 16-bit PCM WAV is supported for ASR in Doubao mode.",
                        status_code=415,
                    )
                if wav_file.getcomptype() != "NONE":
                    raise SFError(
                        message="Compressed WAV is not supported for ASR in Doubao mode.",
                        status_code=415,
                    )
                pcm_bytes = wav_file.readframes(wav_file.getnframes())
                return pcm_bytes, int(wav_file.getframerate()), int(wav_file.getnchannels())

        if sample_rate and channels:
            return raw_audio, int(sample_rate), int(channels)

        raise SFError(
            message="Only 16-bit PCM WAV is supported for ASR upload in Doubao mode.",
            status_code=415,
        )
