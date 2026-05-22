from __future__ import annotations

import asyncio
import json
import os
import uuid
import wave
from dataclasses import dataclass
from io import BytesIO
from typing import Any, Dict, Optional

import websockets

from backend.siliconflow_client import SFError


# Protocol constants
_PROTOCOL_VERSION = 0b0001
_HEADER_SIZE_WORDS = 0b0001
_NO_COMPRESSION = 0b0000
_JSON_SERIALIZATION = 0b0001
_RAW_SERIALIZATION = 0b0000
_FLAG_EVENT = 0b0100

# Message type
_FULL_CLIENT_REQUEST = 0b0001
_FULL_SERVER_RESPONSE = 0b1001
_AUDIO_ONLY_REQUEST = 0b0010
_AUDIO_ONLY_RESPONSE = 0b1011
_ERROR_INFORMATION = 0b1111

# Client events
_EVENT_START_CONNECTION = 1
_EVENT_FINISH_CONNECTION = 2
_EVENT_START_SESSION = 100
_EVENT_FINISH_SESSION = 102
_EVENT_TASK_REQUEST = 200
_EVENT_END_ASR = 400
_EVENT_CHAT_TTS_TEXT = 500
_EVENT_CHAT_TEXT_QUERY = 501
_EVENT_CLIENT_INTERRUPT = 515

# Server events
_EVENT_CONNECTION_STARTED = 50
_EVENT_SESSION_STARTED = 150
_EVENT_SESSION_FAILED = 153
_EVENT_ASR_RESPONSE = 451
_EVENT_ASR_ENDED = 459
_EVENT_TTS_RESPONSE = 352
_EVENT_TTS_ENDED = 359
_EVENT_CHAT_TEXT_QUERY_CONFIRMED = 553
_EVENT_DIALOG_COMMON_ERROR = 599
_DOUBAO_TTS_WARMUP_ENABLED = os.getenv("DOUBAO_TTS_WARMUP", "false").strip().lower() == "true"
_DOUBAO_TTS_STREAM_DEADLINE_SEC = max(
    4.0,
    float(os.getenv("DOUBAO_TTS_STREAM_DEADLINE_SEC", "6")),
)

_CONNECT_SCOPE_EVENTS = {
    _EVENT_START_CONNECTION,
    _EVENT_FINISH_CONNECTION,
    50,
    51,
    52,
}


@dataclass
class _ParsedFrame:
    message_type: int
    flags: int
    event: Optional[int]
    payload: bytes
    payload_json: Optional[Dict[str, Any]]
    session_id: str
    connect_id: str
    error_code: Optional[int]


@dataclass
class RealtimeStreamSession:
    ws: Any
    ws_cm: Any
    connect_id: str
    session_id: str
    model: str
    speaker: str
    input_mod: str


class DoubaoRealtimeClient:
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
        self._app_id = app_id.strip()
        self._access_token = access_token.strip()
        self._secret_key = secret_key.strip()
        self._ws_url = ws_url.strip()
        self._resource_id = resource_id.strip() or "volc.speech.dialog"
        self._app_key = app_key.strip() or "PlgvMymc7f3tQnJ6"
        self._model = model.strip() or "1.2.1.1"
        self._speaker = speaker.strip() or "zh_female_vv_jupiter_bigtts"
        self._timeout_seconds = max(
            1.0,
            float(os.getenv("DOUBAO_REALTIME_RECV_TIMEOUT_SEC", "8.0")),
        )

    async def close(self) -> None:
        # Realtime calls are short-lived and each call manages its own websocket.
        return None

    def is_configured(self) -> bool:
        return bool(
            self._app_id
            and self._access_token
            and self._secret_key
            and self._ws_url
            and self._resource_id
            and self._app_key
        )

    async def speech_to_text(
        self,
        *,
        pcm_bytes: bytes,
        sample_rate: int = 16000,
        channels: int = 1,
        model: Optional[str] = None,
    ) -> str:
        if not self.is_configured():
            raise SFError(message="Doubao Realtime credentials are incomplete for ASR.", status_code=401)
        if not pcm_bytes:
            raise SFError(message="ASR audio bytes are empty.", status_code=400)

        session_id = str(uuid.uuid4())
        runtime_model = (model or self._model).strip() or self._model

        async with self._connect() as ws:
            await self._send_json_event(
                ws,
                event=_EVENT_START_CONNECTION,
                payload={},
            )
            await self._wait_for_event(ws, {_EVENT_CONNECTION_STARTED})

            start_session_payload = {
                "asr": {
                    "audio_info": {
                        "format": "pcm",
                        "sample_rate": int(sample_rate),
                        "channel": int(channels),
                    },
                    "extra": {
                        "end_smooth_window_ms": 1000,
                        "enable_custom_vad": False,
                    },
                },
                "dialog": {
                    "extra": {
                        "input_mod": "audio_file",
                        "model": runtime_model,
                    }
                },
            }
            await self._send_json_event(
                ws,
                event=_EVENT_START_SESSION,
                payload=start_session_payload,
                session_id=session_id,
            )
            session_frame = await self._wait_for_event(ws, {_EVENT_SESSION_STARTED, _EVENT_SESSION_FAILED})
            if session_frame.event == _EVENT_SESSION_FAILED:
                raise self._build_event_error(session_frame, "StartSession failed for ASR.")
            runtime_session_id = session_frame.session_id or session_id

            # Recommended: 20ms/frame for 16k PCM16 mono -> 640 bytes
            frame_size = max(320, int(sample_rate * channels * 2 * 0.02))
            for offset in range(0, len(pcm_bytes), frame_size):
                chunk = pcm_bytes[offset : offset + frame_size]
                await self._send_audio_event(
                    ws,
                    event=_EVENT_TASK_REQUEST,
                    audio_chunk=chunk,
                    session_id=runtime_session_id,
                )

            await self._send_json_event(
                ws,
                event=_EVENT_END_ASR,
                payload={},
                session_id=runtime_session_id,
            )

            recognized_text = ""
            while True:
                frame = await self._recv_frame(ws, timeout=self._timeout_seconds)
                self._raise_if_error_frame(frame, "ASR stream failed.")
                if frame.event == _EVENT_DIALOG_COMMON_ERROR:
                    raise self._build_event_error(frame, "ASR failed on server side.")
                if frame.event == _EVENT_SESSION_FAILED:
                    raise self._build_event_error(frame, "ASR session failed.")
                if frame.event == _EVENT_ASR_RESPONSE and frame.payload_json is not None:
                    text_candidate = self._extract_asr_text(frame.payload_json)
                    if text_candidate:
                        recognized_text = text_candidate
                    continue
                if frame.event == _EVENT_ASR_ENDED:
                    # Stop any implicit model response from server;
                    # we only need ASR text and keep chat logic local.
                    await self._safe_send_json_event(
                        ws,
                        event=_EVENT_CLIENT_INTERRUPT,
                        payload={},
                        session_id=runtime_session_id,
                    )
                    break

            await self._safe_send_json_event(
                ws,
                event=_EVENT_FINISH_SESSION,
                payload={},
                session_id=runtime_session_id,
            )
            await self._safe_send_json_event(
                ws,
                event=_EVENT_FINISH_CONNECTION,
                payload={},
            )

        if not recognized_text.strip():
            raise SFError(message="Doubao Realtime ASR returned empty text.", status_code=502)
        return recognized_text.strip()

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
        if not self.is_configured():
            raise SFError(message="Doubao Realtime credentials are incomplete.", status_code=401)

        runtime_model = (model or self._model).strip() or self._model
        runtime_speaker = (speaker or self._speaker).strip() or self._speaker
        runtime_input_mod = (input_mod or "push_to_talk").strip() or "push_to_talk"
        connect_id = str(uuid.uuid4())
        requested_session_id = str(uuid.uuid4())

        ws_cm = self._connect()
        ws = await ws_cm.__aenter__()
        try:
            await self._send_json_event(
                ws,
                event=_EVENT_START_CONNECTION,
                payload={},
            )
            await self._wait_for_event(ws, {_EVENT_CONNECTION_STARTED})

            dialog_payload: Dict[str, Any] = {
                "extra": {
                    "input_mod": runtime_input_mod,
                    "model": runtime_model,
                }
            }
            if bot_name and bot_name.strip():
                dialog_payload["bot_name"] = bot_name.strip()[:20]
            if system_role and system_role.strip():
                dialog_payload["system_role"] = system_role.strip()
            if speaking_style and speaking_style.strip():
                dialog_payload["speaking_style"] = speaking_style.strip()

            start_session_payload = {
                "asr": {
                    "audio_info": {
                        "format": "pcm",
                        "sample_rate": int(sample_rate),
                        "channel": int(channels),
                    },
                    "extra": {
                        "end_smooth_window_ms": 1000,
                        "enable_custom_vad": False,
                    },
                },
                "tts": {
                    "speaker": runtime_speaker,
                    "audio_config": {
                        "channel": 1,
                        "format": "pcm_s16le",
                        "sample_rate": 24000,
                    },
                },
                "dialog": dialog_payload,
            }
            await self._send_json_event(
                ws,
                event=_EVENT_START_SESSION,
                payload=start_session_payload,
                session_id=requested_session_id,
            )
            session_frame = await self._wait_for_event(ws, {_EVENT_SESSION_STARTED, _EVENT_SESSION_FAILED})
            if session_frame.event == _EVENT_SESSION_FAILED:
                raise self._build_event_error(session_frame, "StartSession failed.")
            runtime_session_id = session_frame.session_id or requested_session_id
            return RealtimeStreamSession(
                ws=ws,
                ws_cm=ws_cm,
                connect_id=connect_id,
                session_id=runtime_session_id,
                model=runtime_model,
                speaker=runtime_speaker,
                input_mod=runtime_input_mod,
            )
        except Exception:
            try:
                await ws_cm.__aexit__(None, None, None)
            except Exception:
                pass
            raise

    async def close_stream_session(self, session: RealtimeStreamSession) -> None:
        try:
            await self._safe_send_json_event(
                session.ws,
                event=_EVENT_FINISH_SESSION,
                payload={},
                session_id=session.session_id,
            )
            await self._safe_send_json_event(
                session.ws,
                event=_EVENT_FINISH_CONNECTION,
                payload={},
            )
        finally:
            await session.ws_cm.__aexit__(None, None, None)

    async def stream_send_audio_chunk(self, session: RealtimeStreamSession, audio_chunk: bytes) -> None:
        if not audio_chunk:
            return
        await self._send_audio_event(
            session.ws,
            event=_EVENT_TASK_REQUEST,
            audio_chunk=audio_chunk,
            session_id=session.session_id,
        )

    async def stream_end_asr(self, session: RealtimeStreamSession) -> None:
        await self._send_json_event(
            session.ws,
            event=_EVENT_END_ASR,
            payload={},
            session_id=session.session_id,
        )

    async def stream_chat_text_query(self, session: RealtimeStreamSession, text: str) -> None:
        cleaned = text.strip()
        if not cleaned:
            return
        await self._send_json_event(
            session.ws,
            event=_EVENT_CHAT_TEXT_QUERY,
            payload={"content": cleaned},
            session_id=session.session_id,
        )

    async def stream_chat_tts_text(self, session: RealtimeStreamSession, text: str) -> None:
        cleaned = text.strip()
        if not cleaned:
            return
        for packet in self._build_chat_tts_packets(cleaned):
            await self._send_json_event(
                session.ws,
                event=_EVENT_CHAT_TTS_TEXT,
                payload=packet,
                session_id=session.session_id,
            )

    async def stream_client_interrupt(self, session: RealtimeStreamSession) -> None:
        await self._send_json_event(
            session.ws,
            event=_EVENT_CLIENT_INTERRUPT,
            payload={},
            session_id=session.session_id,
        )

    async def stream_recv(self, session: RealtimeStreamSession, timeout: float = 60.0) -> _ParsedFrame:
        return await self._recv_frame(session.ws, timeout=timeout)

    async def text_to_speech(
        self,
        *,
        text: str,
        model: Optional[str] = None,
        speaker: Optional[str] = None,
        _force_warmup: bool = False,
    ) -> tuple[bytes, str]:
        if not self.is_configured():
            raise SFError(message="Doubao Realtime credentials are incomplete for TTS.", status_code=401)
        cleaned = text.strip()
        if not cleaned:
            raise SFError(message="TTS text is empty.", status_code=400)

        session_id = str(uuid.uuid4())
        runtime_model = (model or self._model).strip() or self._model
        runtime_speaker = (speaker or self._speaker).strip() or self._speaker
        warmup_enabled = bool(_force_warmup or _DOUBAO_TTS_WARMUP_ENABLED)

        async with self._connect() as ws:
            await self._send_json_event(
                ws,
                event=_EVENT_START_CONNECTION,
                payload={},
            )
            await self._wait_for_event(ws, {_EVENT_CONNECTION_STARTED})

            start_session_payload = {
                "asr": {
                    "audio_info": {
                        "format": "pcm",
                        "sample_rate": 16000,
                        "channel": 1,
                    },
                    "extra": {
                        "end_smooth_window_ms": 1000,
                        "enable_custom_vad": False,
                    },
                },
                "dialog": {
                    "extra": {
                        "input_mod": "text",
                        "model": runtime_model,
                    }
                },
                "tts": {
                    "speaker": runtime_speaker,
                    "audio_config": {
                        "channel": 1,
                        "format": "pcm_s16le",
                        "sample_rate": 24000,
                    },
                },
            }
            await self._send_json_event(
                ws,
                event=_EVENT_START_SESSION,
                payload=start_session_payload,
                session_id=session_id,
            )
            session_frame = await self._wait_for_event(ws, {_EVENT_SESSION_STARTED, _EVENT_SESSION_FAILED})
            if session_frame.event == _EVENT_SESSION_FAILED:
                raise self._build_event_error(session_frame, "StartSession failed for TTS.")
            runtime_session_id = session_frame.session_id or session_id

            # 默认关闭 warmup，避免 warmup 文本漏进可听音频（例如偶发 “HI”）。
            if warmup_enabled:
                await self._send_json_event(
                    ws,
                    event=_EVENT_CHAT_TEXT_QUERY,
                    payload={"content": "收到"},
                    session_id=runtime_session_id,
                )
                warmup_deadline = asyncio.get_running_loop().time() + 2.0
                while asyncio.get_running_loop().time() < warmup_deadline:
                    try:
                        frame = await self._recv_frame(ws, timeout=0.4)
                    except SFError as exc:
                        if exc.status_code == 504:
                            continue
                        raise
                    self._raise_if_error_frame(frame, "TTS warmup failed.")
                    if frame.event == _EVENT_DIALOG_COMMON_ERROR:
                        raise self._build_event_error(frame, "TTS warmup failed on server side.")
                    if frame.event == _EVENT_SESSION_FAILED:
                        raise self._build_event_error(frame, "TTS warmup session failed.")
                    if frame.event == _EVENT_CHAT_TEXT_QUERY_CONFIRMED:
                        break

                await self._safe_send_json_event(
                    ws,
                    event=_EVENT_CLIENT_INTERRUPT,
                    payload={},
                    session_id=runtime_session_id,
                )
                for _ in range(6):
                    try:
                        frame = await self._recv_frame(ws, timeout=0.2)
                    except SFError as exc:
                        if exc.status_code == 504:
                            break
                        raise
                    self._raise_if_error_frame(frame, "TTS warmup drain failed.")
                    if frame.event == _EVENT_DIALOG_COMMON_ERROR:
                        raise self._build_event_error(frame, "TTS warmup drain failed on server side.")
                    if frame.event == _EVENT_SESSION_FAILED:
                        raise self._build_event_error(frame, "TTS warmup drain session failed.")
                    if frame.event == _EVENT_TTS_ENDED:
                        break

            for packet in self._build_chat_tts_packets(cleaned):
                await self._send_json_event(
                    ws,
                    event=_EVENT_CHAT_TTS_TEXT,
                    payload=packet,
                    session_id=runtime_session_id,
                )

            audio_chunks: list[bytes] = []
            loop = asyncio.get_running_loop()
            deadline = loop.time() + _DOUBAO_TTS_STREAM_DEADLINE_SEC
            while True:
                remaining = deadline - loop.time()
                if remaining <= 0:
                    raise SFError(
                        message="Doubao Realtime TTS timed out waiting audio frames.",
                        status_code=504,
                    )
                try:
                    frame = await self._recv_frame(ws, timeout=min(2.0, max(0.2, remaining)))
                except SFError as exc:
                    if exc.status_code == 504:
                        # 短轮询下读超时属于可恢复噪声，直到总 deadline 才判失败。
                        continue
                    raise

                self._raise_if_error_frame(frame, "TTS stream failed.")
                if frame.event == _EVENT_DIALOG_COMMON_ERROR:
                    raise self._build_event_error(frame, "TTS failed on server side.")
                if frame.event == _EVENT_SESSION_FAILED:
                    raise self._build_event_error(frame, "TTS session failed.")
                if frame.event == _EVENT_TTS_RESPONSE:
                    if frame.payload:
                        audio_chunks.append(frame.payload)
                    continue
                if frame.event == _EVENT_TTS_ENDED:
                    break

            await self._safe_send_json_event(
                ws,
                event=_EVENT_FINISH_SESSION,
                payload={},
                session_id=runtime_session_id,
            )
            await self._safe_send_json_event(
                ws,
                event=_EVENT_FINISH_CONNECTION,
                payload={},
            )

        audio_bytes = b"".join(audio_chunks)
        if not audio_bytes and not warmup_enabled:
            # 某些账号/时段下首轮 ChatTTSText 会空包或长时间无帧；自动做一次“仅内部 warmup”重试。
            return await self.text_to_speech(
                text=cleaned,
                model=runtime_model,
                speaker=runtime_speaker,
                _force_warmup=True,
            )
        if not audio_bytes:
            raise SFError(message="Doubao Realtime TTS returned empty audio.", status_code=502)
        if audio_bytes.startswith(b"OggS"):
            return audio_bytes, "audio/ogg;codecs=opus"
        if audio_bytes.startswith(b"RIFF"):
            return audio_bytes, "audio/wav"
        wav_bytes = self._pcm_s16le_to_wav(audio_bytes, sample_rate=24000, channels=1)
        return wav_bytes, "audio/wav"

    @staticmethod
    def _pcm_s16le_to_wav(pcm_bytes: bytes, *, sample_rate: int, channels: int) -> bytes:
        buffer = BytesIO()
        with wave.open(buffer, "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(pcm_bytes)
        return buffer.getvalue()

    def _connect(self):
        headers = {
            "X-Api-App-ID": self._app_id,
            "X-Api-Access-Key": self._access_token,
            "X-Api-Resource-Id": self._resource_id,
            "X-Api-App-Key": self._app_key,
            "X-Api-Connect-Id": str(uuid.uuid4()),
        }
        return websockets.connect(
            self._ws_url,
            additional_headers=headers,
            max_size=None,
            proxy=None,
            open_timeout=10,
            ping_interval=20,
            ping_timeout=20,
        )

    async def _safe_send_json_event(
        self,
        ws: Any,
        *,
        event: int,
        payload: Dict[str, Any],
        session_id: str = "",
        connect_id: str = "",
    ) -> None:
        try:
            await self._send_json_event(
                ws,
                event=event,
                payload=payload,
                session_id=session_id,
                connect_id=connect_id,
            )
        except Exception:
            return None

    async def _send_json_event(
        self,
        ws: Any,
        *,
        event: int,
        payload: Dict[str, Any],
        session_id: str = "",
        connect_id: str = "",
    ) -> None:
        self._validate_event_ids(event=event, session_id=session_id, connect_id=connect_id)
        payload_bytes = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        frame_bytes = self._pack_frame(
            message_type=_FULL_CLIENT_REQUEST,
            flags=_FLAG_EVENT,
            serialization=_JSON_SERIALIZATION,
            payload=payload_bytes,
            event=event,
            session_id=session_id,
            connect_id=connect_id,
        )
        await ws.send(frame_bytes)

    async def _send_audio_event(
        self,
        ws: Any,
        *,
        event: int,
        audio_chunk: bytes,
        session_id: str,
    ) -> None:
        self._validate_event_ids(event=event, session_id=session_id, connect_id="")
        frame_bytes = self._pack_frame(
            message_type=_AUDIO_ONLY_REQUEST,
            flags=_FLAG_EVENT,
            serialization=_RAW_SERIALIZATION,
            payload=audio_chunk,
            event=event,
            session_id=session_id,
            connect_id="",
        )
        await ws.send(frame_bytes)

    async def _wait_for_event(self, ws: Any, target_events: set[int]) -> _ParsedFrame:
        while True:
            frame = await self._recv_frame(ws, timeout=self._timeout_seconds)
            self._raise_if_error_frame(frame, "Realtime handshake failed.")
            if frame.event in target_events:
                return frame
            if frame.event == _EVENT_DIALOG_COMMON_ERROR:
                raise self._build_event_error(frame, "Realtime returned a dialog error.")
            if frame.event == _EVENT_SESSION_FAILED:
                raise self._build_event_error(frame, "Realtime session failed.")

    async def _recv_frame(self, ws: Any, timeout: float) -> _ParsedFrame:
        try:
            raw = await asyncio.wait_for(ws.recv(), timeout=timeout)
        except asyncio.TimeoutError as exc:
            raise SFError(message="Doubao Realtime stream timed out.", status_code=504) from exc
        except Exception as exc:
            raise SFError(message=f"Doubao Realtime websocket recv failed: {exc}", status_code=502) from exc

        if isinstance(raw, str):
            raw_bytes = raw.encode("utf-8")
        else:
            raw_bytes = bytes(raw)
        return self._parse_frame(raw_bytes)

    def _pack_frame(
        self,
        *,
        message_type: int,
        flags: int,
        serialization: int,
        payload: bytes,
        event: Optional[int],
        session_id: str,
        connect_id: str,
    ) -> bytes:
        header = bytes(
            [
                (_PROTOCOL_VERSION << 4) | _HEADER_SIZE_WORDS,
                (message_type << 4) | (flags & 0x0F),
                (serialization << 4) | _NO_COMPRESSION,
                0x00,
            ]
        )

        optional = bytearray()
        if event is not None:
            optional.extend(int(event).to_bytes(4, byteorder="big", signed=False))

        if connect_id:
            connect_bytes = connect_id.encode("utf-8")
            optional.extend(len(connect_bytes).to_bytes(4, byteorder="big", signed=False))
            optional.extend(connect_bytes)

        if session_id:
            session_bytes = session_id.encode("utf-8")
            optional.extend(len(session_bytes).to_bytes(4, byteorder="big", signed=False))
            optional.extend(session_bytes)

        payload_size = len(payload).to_bytes(4, byteorder="big", signed=False)
        return header + bytes(optional) + payload_size + payload

    def _parse_frame(self, data: bytes) -> _ParsedFrame:
        if len(data) < 8:
            raise SFError(message="Realtime frame too short.", status_code=502)

        byte0, byte1, byte2, _ = data[:4]
        header_words = byte0 & 0x0F
        message_type = (byte1 >> 4) & 0x0F
        flags = byte1 & 0x0F
        serialization = (byte2 >> 4) & 0x0F

        offset = header_words * 4
        if offset > len(data):
            raise SFError(message="Realtime frame header is invalid.", status_code=502)

        error_code: Optional[int] = None
        event: Optional[int] = None
        connect_id = ""
        session_id = ""

        if message_type == _ERROR_INFORMATION:
            if offset + 4 > len(data):
                raise SFError(message="Realtime error frame is malformed.", status_code=502)
            error_code = int.from_bytes(data[offset : offset + 4], byteorder="big", signed=False)
            offset += 4

        if flags & _FLAG_EVENT:
            if offset + 4 > len(data):
                raise SFError(message="Realtime event frame is malformed.", status_code=502)
            event = int.from_bytes(data[offset : offset + 4], byteorder="big", signed=False)
            offset += 4

        offset, connect_id, session_id = self._parse_optional_ids(data, offset, event, message_type)

        if offset + 4 > len(data):
            raise SFError(message="Realtime frame missing payload length.", status_code=502)
        payload_size = int.from_bytes(data[offset : offset + 4], byteorder="big", signed=False)
        payload_start = offset + 4
        payload_end = payload_start + payload_size
        if payload_end > len(data):
            raise SFError(message="Realtime payload length exceeds frame size.", status_code=502)
        payload = data[payload_start:payload_end]

        payload_json: Optional[Dict[str, Any]] = None
        if serialization == _JSON_SERIALIZATION and payload:
            try:
                parsed = json.loads(payload.decode("utf-8"))
                if isinstance(parsed, dict):
                    payload_json = parsed
                else:
                    payload_json = {"data": parsed}
            except Exception:
                payload_json = {"raw": payload.decode("utf-8", errors="ignore")}

        return _ParsedFrame(
            message_type=message_type,
            flags=flags,
            event=event,
            payload=payload,
            payload_json=payload_json,
            session_id=session_id,
            connect_id=connect_id,
            error_code=error_code,
        )

    def _parse_optional_ids(
        self,
        data: bytes,
        offset: int,
        event: Optional[int],
        _message_type: int,
    ) -> tuple[int, str, str]:
        connect_id = ""
        session_id = ""

        if self._looks_like_payload_size_position(data, offset):
            return offset, connect_id, session_id

        if event in _CONNECT_SCOPE_EVENTS:
            one = self._try_parse_id_field(data, offset)
            if one is not None and self._looks_like_payload_size_position(data, one[0]):
                connect_id = one[1]
                return one[0], connect_id, session_id
            return offset, connect_id, session_id

        if event is not None and event >= 100:
            # Session-scope events should carry session_id.
            one = self._try_parse_id_field(data, offset)
            if one is not None and self._looks_like_payload_size_position(data, one[0]):
                session_id = one[1]
                return one[0], connect_id, session_id

            # Compatibility fallback: allow connect_id + session_id ordering.
            if one is not None:
                second = self._try_parse_id_field(data, one[0])
                if second is not None and self._looks_like_payload_size_position(data, second[0]):
                    connect_id = one[1]
                    session_id = second[1]
                    return second[0], connect_id, session_id
            return offset, connect_id, session_id

        # Unknown event type: keep legacy best-effort parsing.
        one_field = self._try_parse_id_field(data, offset)
        if one_field is not None and self._looks_like_payload_size_position(data, one_field[0]):
            return one_field[0], one_field[1], ""
        return offset, connect_id, session_id

    @staticmethod
    def _validate_event_ids(*, event: int, session_id: str, connect_id: str) -> None:
        if event >= 100 and not session_id:
            raise SFError(message=f"Realtime session event {event} requires session_id.", status_code=400)
        if event in _CONNECT_SCOPE_EVENTS and session_id:
            raise SFError(message=f"Realtime connect event {event} must not include session_id.", status_code=400)
        if event not in _CONNECT_SCOPE_EVENTS and connect_id:
            raise SFError(message=f"Realtime non-connect event {event} must not include connect_id.", status_code=400)

    @staticmethod
    def _try_parse_id_field(data: bytes, offset: int) -> Optional[tuple[int, str]]:
        if offset + 4 > len(data):
            return None
        size = int.from_bytes(data[offset : offset + 4], byteorder="big", signed=False)
        value_start = offset + 4
        value_end = value_start + size
        if size < 0 or value_end > len(data):
            return None
        value = data[value_start:value_end].decode("utf-8", errors="ignore").strip()
        return value_end, value

    @staticmethod
    def _looks_like_payload_size_position(data: bytes, offset: int) -> bool:
        if offset + 4 > len(data):
            return False
        payload_size = int.from_bytes(data[offset : offset + 4], byteorder="big", signed=False)
        return offset + 4 + payload_size == len(data)

    def _raise_if_error_frame(self, frame: _ParsedFrame, fallback: str) -> None:
        if frame.message_type != _ERROR_INFORMATION:
            return
        payload = frame.payload_json or {}
        message = None
        if isinstance(payload, dict):
            message = payload.get("error") or payload.get("message")
        if not isinstance(message, str) or not message.strip():
            message = f"{fallback} error_code={frame.error_code}"
        raise SFError(
            message=message,
            status_code=502,
            payload={
                "error_code": frame.error_code,
                "payload": payload,
            },
        )

    @staticmethod
    def _collect_text_candidates(node: Any, *, depth: int = 0) -> list[str]:
        if depth > 4:
            return []
        candidates: list[str] = []
        if isinstance(node, str):
            cleaned = node.strip()
            if cleaned:
                candidates.append(cleaned)
            return candidates
        if isinstance(node, list):
            for item in node:
                candidates.extend(DoubaoRealtimeClient._collect_text_candidates(item, depth=depth + 1))
            return candidates
        if not isinstance(node, dict):
            return candidates

        primary_keys = ("text", "transcript", "content", "utterance", "sentence")
        nested_keys = ("results", "result", "alternatives", "data", "payload")

        for key in primary_keys:
            if key not in node:
                continue
            value = node.get(key)
            if isinstance(value, str):
                cleaned = value.strip()
                if cleaned:
                    candidates.append(cleaned)
            else:
                candidates.extend(DoubaoRealtimeClient._collect_text_candidates(value, depth=depth + 1))

        for key in nested_keys:
            if key in node:
                candidates.extend(DoubaoRealtimeClient._collect_text_candidates(node.get(key), depth=depth + 1))

        return candidates

    @staticmethod
    def _extract_asr_text(payload: Dict[str, Any]) -> str:
        results = payload.get("results")
        if isinstance(results, list):
            candidates = DoubaoRealtimeClient._collect_text_candidates(results)
            if candidates:
                return max(candidates, key=len)

        for key in ("result", "data", "payload"):
            if key not in payload:
                continue
            candidates = DoubaoRealtimeClient._collect_text_candidates(payload.get(key))
            if candidates:
                return max(candidates, key=len)

        candidates = DoubaoRealtimeClient._collect_text_candidates(payload)
        return max(candidates, key=len) if candidates else ""

    @staticmethod
    def extract_asr_text(payload: Dict[str, Any]) -> str:
        return DoubaoRealtimeClient._extract_asr_text(payload)

    @staticmethod
    def _build_chat_tts_packets(text: str, chunk_chars: int = 160) -> list[Dict[str, Any]]:
        cleaned = text.strip()
        if not cleaned:
            return []
        chunks = [cleaned[i : i + chunk_chars] for i in range(0, len(cleaned), chunk_chars)]
        packets: list[Dict[str, Any]] = []
        packets.append({"start": True, "content": chunks[0], "end": False})
        for chunk in chunks[1:]:
            packets.append({"start": False, "content": chunk, "end": False})
        packets.append({"start": False, "content": "", "end": True})
        return packets

    @staticmethod
    def _build_event_error(frame: _ParsedFrame, fallback: str) -> SFError:
        payload = frame.payload_json or {}
        message = fallback
        status_code: Optional[int] = None
        if isinstance(payload, dict):
            status_raw = payload.get("status_code")
            if isinstance(status_raw, (int, str)):
                try:
                    status_code = int(status_raw)
                except Exception:
                    status_code = None
            msg = payload.get("message") or payload.get("error")
            if isinstance(msg, str) and msg.strip():
                message = msg.strip()
        return SFError(message=message, status_code=status_code or 502, payload=payload if isinstance(payload, dict) else None)

