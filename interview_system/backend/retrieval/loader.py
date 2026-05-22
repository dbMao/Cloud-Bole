from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from backend.config import PROJECT_ROOT


TARGET_ROLES = ("java", "cpp", "php")
TARGET_TYPES = ("technical", "scenario", "behavioral")
CLEANED_ROOT = PROJECT_ROOT / "interview_system" / "knowledge_base" / "cleaned_json"
EMBEDDINGS_ROOT = PROJECT_ROOT / "interview_system" / "knowledge_base" / "embeddings"


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return "\n".join(piece for piece in (clean_text(item) for item in value) if piece).strip()
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u00a0", " ").strip()
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def ensure_string_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        items = [clean_text(item) for item in value]
        return [item for item in items if item]
    text = clean_text(value)
    if not text:
        return []
    lines: list[str] = []
    for line in text.splitlines():
        normalized = re.sub(r"^\s*[-*]\s*", "", line).strip()
        if normalized:
            lines.append(normalized)
    return lines or [text]


def normalize_topic(topic: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "_", clean_text(topic)).strip("_").lower()
    normalized = re.sub(r"_+", "_", normalized)
    return normalized or "general"


def normalize_search_text(value: str) -> str:
    normalized = clean_text(value).lower()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def extract_terms(text: str) -> list[str]:
    normalized = normalize_search_text(text)
    if not normalized:
        return []
    chinese_terms = re.findall(r"[\u4e00-\u9fff]{2,8}", normalized)
    english_terms = re.findall(r"[a-z0-9_+#.-]{2,32}", normalized)
    terms: list[str] = []
    seen: set[str] = set()
    for term in [normalized, *chinese_terms, *english_terms]:
        cleaned = term.strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        terms.append(cleaned)
    return terms


@dataclass(slots=True)
class InterviewQuestionRecord:
    id: str
    role: str
    type: str
    topic: str
    difficulty: str
    source: str
    tags: list[str]
    question: str
    key_points: list[str]
    answer: str
    follow_ups: list[str]
    related_knowledge: list[str]
    handling_framework: list[str] = field(default_factory=list)
    star_example: str = ""
    embedding_text: str = ""
    embedding: list[float] = field(default_factory=list)
    embedding_norm: float = 0.0
    original_md_path: str = ""
    original_json_path: str = ""
    search_blob: str = ""

    def to_question_snapshot(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "role": self.role,
            "type": self.type,
            "topic": self.topic,
            "difficulty": self.difficulty,
            "question": self.question,
            "tags": list(self.tags),
        }


@dataclass(slots=True)
class InterviewDataset:
    records: list[InterviewQuestionRecord]
    by_id: dict[str, InterviewQuestionRecord]
    metadata: dict[str, dict[str, int]]
    index_by_role: dict[str, list[str]]
    index_by_type: dict[str, list[str]]
    index_by_topic: dict[str, list[str]]
    index_by_difficulty: dict[str, list[str]]


class InterviewDataLoader:
    def __init__(
        self,
        cleaned_root: Path = CLEANED_ROOT,
        embeddings_root: Path = EMBEDDINGS_ROOT,
    ) -> None:
        self.cleaned_root = cleaned_root
        self.embeddings_root = embeddings_root

    def load(self) -> InterviewDataset:
        records_by_id: dict[str, InterviewQuestionRecord] = {}

        for role in TARGET_ROLES:
            for question_type in TARGET_TYPES:
                base_dir = self.cleaned_root / role / question_type
                if not base_dir.exists():
                    continue
                for path in sorted(base_dir.rglob("*.json")):
                    payload = json.loads(path.read_text(encoding="utf-8"))
                    if not isinstance(payload, list):
                        continue
                    relative_path = path.relative_to(PROJECT_ROOT).as_posix()
                    for row in payload:
                        if not isinstance(row, dict):
                            continue
                        record_id = clean_text(row.get("id"))
                        question = clean_text(row.get("question"))
                        answer = clean_text(row.get("answer"))
                        if not record_id or not question or not answer:
                            continue
                        record = InterviewQuestionRecord(
                            id=record_id,
                            role=clean_text(row.get("role")) or role,
                            type=clean_text(row.get("type")) or question_type,
                            topic=normalize_topic(clean_text(row.get("topic")) or path.stem.removesuffix("_cleaned")),
                            difficulty=(clean_text(row.get("difficulty")) or "medium").lower(),
                            source=clean_text(row.get("source")) or "cleaned_from_question_bank_md",
                            tags=ensure_string_list(row.get("tags")),
                            question=question,
                            key_points=ensure_string_list(row.get("key_points")),
                            answer=answer,
                            follow_ups=ensure_string_list(row.get("follow_ups")),
                            related_knowledge=ensure_string_list(row.get("related_knowledge")),
                            handling_framework=ensure_string_list(row.get("handling_framework")),
                            star_example=clean_text(row.get("star_example")),
                            embedding_text=clean_text(row.get("embedding_text")),
                            original_md_path=clean_text(row.get("original_md_path")),
                            original_json_path=relative_path,
                        )
                        record.search_blob = normalize_search_text(
                            " ".join(
                                [
                                    record.question,
                                    " ".join(record.key_points),
                                    record.answer,
                                    " ".join(record.follow_ups),
                                    " ".join(record.tags),
                                    record.topic,
                                    record.type,
                                    record.difficulty,
                                    " ".join(record.related_knowledge),
                                ]
                            )
                        )
                        records_by_id[record.id] = record

        for role in TARGET_ROLES:
            for question_type in TARGET_TYPES:
                base_dir = self.embeddings_root / role / question_type
                if not base_dir.exists():
                    continue
                for path in sorted(base_dir.rglob("*_embeddings.jsonl")):
                    with path.open("r", encoding="utf-8") as handle:
                        for line in handle:
                            line = line.strip()
                            if not line:
                                continue
                            row = json.loads(line)
                            if not isinstance(row, dict):
                                continue
                            record_id = clean_text(row.get("id"))
                            record = records_by_id.get(record_id)
                            if record is None:
                                continue
                            embedding = row.get("embedding")
                            if isinstance(embedding, list):
                                vector = [float(value) for value in embedding]
                                record.embedding = vector
                                record.embedding_norm = math.sqrt(sum(value * value for value in vector))
                            record.embedding_text = clean_text(row.get("embedding_text")) or record.embedding_text

        records = list(records_by_id.values())
        metadata = {
            "roles": dict(Counter(record.role for record in records)),
            "types": dict(Counter(record.type for record in records)),
            "topics": dict(Counter(record.topic for record in records)),
            "difficulties": dict(Counter(record.difficulty for record in records)),
        }
        index_by_role: dict[str, list[str]] = defaultdict(list)
        index_by_type: dict[str, list[str]] = defaultdict(list)
        index_by_topic: dict[str, list[str]] = defaultdict(list)
        index_by_difficulty: dict[str, list[str]] = defaultdict(list)

        for record in records:
            index_by_role[record.role].append(record.id)
            index_by_type[record.type].append(record.id)
            index_by_topic[record.topic].append(record.id)
            index_by_difficulty[record.difficulty].append(record.id)

        return InterviewDataset(
            records=records,
            by_id=records_by_id,
            metadata=metadata,
            index_by_role=dict(index_by_role),
            index_by_type=dict(index_by_type),
            index_by_topic=dict(index_by_topic),
            index_by_difficulty=dict(index_by_difficulty),
        )
