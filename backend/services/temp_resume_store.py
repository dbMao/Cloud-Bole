from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from threading import Lock
from typing import Dict, Optional
from uuid import uuid4


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _preview(text: str, max_length: int = 100) -> str:
    cleaned = " ".join(str(text or "").split()).strip()
    if len(cleaned) <= max_length:
        return cleaned
    return f"{cleaned[:max_length]}..."


@dataclass
class TempResumeContext:
    context_id: str
    text: str
    name: str
    source: str
    created_at: datetime
    expires_at: datetime

    def to_public_dict(self) -> Dict[str, str]:
        return {
            "context_id": self.context_id,
            "name": self.name,
            "source": self.source,
            "preview": _preview(self.text),
            "expires_at": self.expires_at.isoformat(),
        }


class TempResumeStore:
    def __init__(self, ttl_seconds: int = 3600, max_items: int = 512, max_text_length: int = 12000) -> None:
        self.ttl_seconds = max(60, int(ttl_seconds))
        self.max_items = max(8, int(max_items))
        self.max_text_length = max(1000, int(max_text_length))
        self._items: Dict[str, TempResumeContext] = {}
        self._lock = Lock()

    def _purge_expired_locked(self, now: Optional[datetime] = None) -> None:
        current = now or _utc_now()
        expired_ids = [context_id for context_id, item in self._items.items() if item.expires_at <= current]
        for context_id in expired_ids:
            self._items.pop(context_id, None)

    def _evict_if_needed_locked(self) -> None:
        if len(self._items) < self.max_items:
            return
        oldest = min(self._items.values(), key=lambda item: (item.expires_at, item.created_at))
        self._items.pop(oldest.context_id, None)

    def create(self, text: str, name: str = "", source: str = "upload") -> Dict[str, str]:
        cleaned_text = str(text or "").strip()
        if not cleaned_text:
            raise ValueError("resume text is empty")

        truncated_text = cleaned_text[: self.max_text_length]
        cleaned_name = str(name or "").strip() or "本次面试简历"
        cleaned_source = str(source or "").strip() or "upload"
        now = _utc_now()
        expires_at = now + timedelta(seconds=self.ttl_seconds)
        context = TempResumeContext(
            context_id=uuid4().hex,
            text=truncated_text,
            name=cleaned_name,
            source=cleaned_source,
            created_at=now,
            expires_at=expires_at,
        )

        with self._lock:
            self._purge_expired_locked(now)
            self._evict_if_needed_locked()
            self._items[context.context_id] = context

        return context.to_public_dict()

    def get(self, context_id: str) -> Optional[TempResumeContext]:
        cleaned_id = str(context_id or "").strip()
        if not cleaned_id:
            return None

        now = _utc_now()
        with self._lock:
            self._purge_expired_locked(now)
            item = self._items.get(cleaned_id)
            if item is None:
                return None
            if item.expires_at <= now:
                self._items.pop(cleaned_id, None)
                return None
            return item

    def get_text(self, context_id: str) -> Optional[str]:
        item = self.get(context_id)
        return item.text if item is not None else None
