from __future__ import annotations

import json
import os
import re
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI, RateLimitError


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTERVIEW_SYSTEM_ROOT = PROJECT_ROOT / "interview_system"
CLEANED_ROOT = INTERVIEW_SYSTEM_ROOT / "knowledge_base" / "cleaned_json"
EMBEDDINGS_ROOT = INTERVIEW_SYSTEM_ROOT / "knowledge_base" / "embeddings"
FAILED_RECORDS_PATH = EMBEDDINGS_ROOT / "failed_records.json"
MANIFEST_PATH = EMBEDDINGS_ROOT / "manifest.json"
TARGET_ROLES = ("java", "cpp", "php")
TARGET_TYPES = ("technical", "scenario", "behavioral")
MAX_EMBED_TEXT_CHARS = 12000
DEFAULT_BATCH_SIZE = 32
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 1.5


@dataclass(frozen=True)
class JsonFileMeta:
    role: str
    question_type: str
    topic: str
    path: Path
    relative_path: str


def load_environment() -> None:
    load_dotenv(PROJECT_ROOT / ".env", override=True)


def first_non_empty_env(*names: str, default: str = "") -> str:
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return default


def normalize_base_url(base_url: str) -> str:
    normalized = base_url.strip().rstrip("/")
    for suffix in ("/embedding", "/embeddings"):
        if normalized.endswith(suffix):
            return normalized[: -len(suffix)]
    return normalized


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        pieces = [clean_text(item) for item in value]
        return "\n".join(piece for piece in pieces if piece)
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
    lines = []
    for line in text.splitlines():
        normalized = re.sub(r"^\s*[-*]\s*", "", line).strip()
        if normalized:
            lines.append(normalized)
    if lines:
        return lines
    return [text]


def render_section(title: str, value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        items = ensure_string_list(value)
        if not items:
            return ""
        body = "\n".join(f"- {item}" for item in items)
    else:
        body = clean_text(value)
        if not body:
            return ""
    return f"{title}\n{body}".strip()


def normalize_embedding_text(text: str) -> str:
    normalized = clean_text(text)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    if len(normalized) > MAX_EMBED_TEXT_CHARS:
        normalized = normalized[:MAX_EMBED_TEXT_CHARS].rstrip()
    return normalized


def build_embedding_text(record: dict[str, Any], question_type: str) -> str:
    existing = clean_text(record.get("embedding_text"))
    if existing:
        return normalize_embedding_text(existing)

    sections = [
        clean_text(record.get("question")),
        render_section("考察点:", record.get("key_points")),
        render_section("参考答案:", record.get("answer")),
        render_section("可追问:", record.get("follow_ups")),
    ]
    if question_type == "scenario":
        sections.append(render_section("处理框架:", record.get("handling_framework")))
    if question_type == "behavioral":
        sections.append(render_section("STAR示例:", record.get("star_example")))
    text = "\n\n".join(section for section in sections if section)
    return normalize_embedding_text(text)


def scan_cleaned_json_files() -> tuple[list[JsonFileMeta], dict[str, Any]]:
    files: list[JsonFileMeta] = []
    role_file_counts = {role: 0 for role in TARGET_ROLES}
    role_record_counts = {role: 0 for role in TARGET_ROLES}
    detailed_rows: list[dict[str, Any]] = []

    for role in TARGET_ROLES:
        role_root = CLEANED_ROOT / role
        if not role_root.exists():
            continue
        for question_type in TARGET_TYPES:
            type_root = role_root / question_type
            if not type_root.exists():
                continue
            for path in sorted(type_root.rglob("*.json")):
                relative_path = path.relative_to(PROJECT_ROOT).as_posix()
                topic = path.stem.removesuffix("_cleaned")
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    record_count = len(data) if isinstance(data, list) else 0
                except Exception:
                    record_count = 0
                files.append(
                    JsonFileMeta(
                        role=role,
                        question_type=question_type,
                        topic=topic,
                        path=path,
                        relative_path=relative_path,
                    )
                )
                role_file_counts[role] += 1
                role_record_counts[role] += record_count
                detailed_rows.append(
                    {
                        "role": role,
                        "type": question_type,
                        "topic": topic,
                        "path": relative_path,
                        "record_count": record_count,
                    }
                )

    summary = {
        "role_file_counts": role_file_counts,
        "role_record_counts": role_record_counts,
        "total_files": len(files),
        "total_records": sum(role_record_counts.values()),
        "files": detailed_rows,
    }
    return files, summary


def print_scan_summary(summary: dict[str, Any]) -> None:
    print("Scan summary:")
    for role in TARGET_ROLES:
        print(
            f"  - {role}: {summary['role_file_counts'][role]} cleaned_json files, "
            f"{summary['role_record_counts'][role]} records"
        )
    print(f"  - total files: {summary['total_files']}")
    print(f"  - total records: {summary['total_records']}")
    print("Scanned files:")
    for item in summary["files"]:
        print(
            f"    * {item['path']} ({item['record_count']} records)"
        )


def ensure_required_environment() -> tuple[str, str, str]:
    base_url = first_non_empty_env(
        "EMBEDDING_BASE_URL",
        "BASE_URL",
        "SF_API_BASE",
        default="https://ark.cn-beijing.volces.com/api/v3",
    )
    api_key = first_non_empty_env(
        "EMBEDDING_API_KEY",
        "API_KEY",
        "OPENAI_API_KEY",
        "SF_API_KEY",
    )
    model_name = first_non_empty_env(
        "EMBEDDING_MODEL_NAME",
        "SF_EMBEDDING_MODEL",
        "ARK_EMBEDDING_MODEL",
    )
    missing = []
    if not base_url.strip():
        missing.append("EMBEDDING_BASE_URL")
    if not api_key.strip():
        missing.append("EMBEDDING_API_KEY")
    if not model_name.strip():
        missing.append("EMBEDDING_MODEL_NAME")
    if missing:
        raise RuntimeError(
            "Missing required embedding environment variables: "
            + ", ".join(missing)
        )
    return normalize_base_url(base_url), api_key.strip(), model_name.strip()


class OpenAICompatibleEmbedder:
    def __init__(self, base_url: str, api_key: str, model_name: str) -> None:
        self.model_name = model_name
        self.client = OpenAI(base_url=base_url, api_key=api_key)

    def _embed_batch(self, texts: list[str]) -> list[list[float]]:
        response = self.client.embeddings.create(model=self.model_name, input=texts)
        return [item.embedding for item in response.data]

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                return self._embed_batch(texts)
            except (APIConnectionError, APITimeoutError, RateLimitError, APIStatusError):
                if attempt == MAX_RETRIES:
                    raise
                time.sleep(RETRY_BACKOFF_SECONDS * attempt)
        raise RuntimeError("Embedding retries exhausted")


def split_and_embed(
    embedder: OpenAICompatibleEmbedder,
    records: list[dict[str, Any]],
    failed_records: list[dict[str, Any]],
    source_file: str,
) -> list[dict[str, Any]]:
    if not records:
        return []

    texts = [record["embedding_text"] for record in records]
    try:
        vectors = embedder.embed_texts(texts)
        created_at = utc_now()
        output_rows: list[dict[str, Any]] = []
        for record, vector in zip(records, vectors, strict=True):
            output_rows.append(
                {
                    "id": record["id"],
                    "role": record["role"],
                    "type": record["type"],
                    "topic": record["topic"],
                    "difficulty": record["difficulty"],
                    "source": record["source"],
                    "tags": record["tags"],
                    "question": record["question"],
                    "embedding_text": record["embedding_text"],
                    "embedding": vector,
                    "original_json_path": source_file,
                    "model": embedder.model_name,
                    "vector_dim": len(vector),
                    "created_at": created_at,
                }
            )
        return output_rows
    except Exception as exc:
        if len(records) == 1:
            record = records[0]
            failed_records.append(
                {
                    "role": record["role"],
                    "type": record["type"],
                    "topic": record["topic"],
                    "id": record["id"],
                    "reason": str(exc),
                    "source_file": source_file,
                }
            )
            return []

    midpoint = len(records) // 2
    left = split_and_embed(embedder, records[:midpoint], failed_records, source_file)
    right = split_and_embed(embedder, records[midpoint:], failed_records, source_file)
    return left + right


def prepare_records(
    input_path: Path,
    meta: JsonFileMeta,
    failed_records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    source_file = input_path.relative_to(PROJECT_ROOT).as_posix()
    try:
        raw_data = json.loads(input_path.read_text(encoding="utf-8"))
    except Exception as exc:
        failed_records.append(
            {
                "role": meta.role,
                "type": meta.question_type,
                "topic": meta.topic,
                "id": "",
                "reason": f"invalid_json: {exc}",
                "source_file": source_file,
            }
        )
        return []

    if not isinstance(raw_data, list):
        failed_records.append(
            {
                "role": meta.role,
                "type": meta.question_type,
                "topic": meta.topic,
                "id": "",
                "reason": "cleaned_json_root_is_not_array",
                "source_file": source_file,
            }
        )
        return []

    prepared: list[dict[str, Any]] = []
    for row in raw_data:
        if not isinstance(row, dict):
            failed_records.append(
                {
                    "role": meta.role,
                    "type": meta.question_type,
                    "topic": meta.topic,
                    "id": "",
                    "reason": "record_is_not_object",
                    "source_file": source_file,
                }
            )
            continue

        record_id = clean_text(row.get("id"))
        question = clean_text(row.get("question"))
        answer = clean_text(row.get("answer"))
        if not record_id:
            failed_records.append(
                {
                    "role": meta.role,
                    "type": meta.question_type,
                    "topic": meta.topic,
                    "id": "",
                    "reason": "missing_id",
                    "source_file": source_file,
                }
            )
            continue
        if not question:
            failed_records.append(
                {
                    "role": meta.role,
                    "type": meta.question_type,
                    "topic": meta.topic,
                    "id": record_id,
                    "reason": "missing_question",
                    "source_file": source_file,
                }
            )
            continue
        if not answer:
            failed_records.append(
                {
                    "role": meta.role,
                    "type": meta.question_type,
                    "topic": meta.topic,
                    "id": record_id,
                    "reason": "missing_answer",
                    "source_file": source_file,
                }
            )
            continue

        embedding_text = build_embedding_text(row, meta.question_type)
        if not embedding_text:
            failed_records.append(
                {
                    "role": meta.role,
                    "type": meta.question_type,
                    "topic": meta.topic,
                    "id": record_id,
                    "reason": "empty_embedding_text",
                    "source_file": source_file,
                }
            )
            continue

        prepared.append(
            {
                "id": record_id,
                "role": clean_text(row.get("role")) or meta.role,
                "type": clean_text(row.get("type")) or meta.question_type,
                "topic": clean_text(row.get("topic")) or meta.topic,
                "difficulty": clean_text(row.get("difficulty")) or "medium",
                "source": clean_text(row.get("source")) or "cleaned_from_question_bank_md",
                "tags": ensure_string_list(row.get("tags")),
                "question": question,
                "embedding_text": embedding_text,
            }
        )
    return prepared


def batched(records: list[dict[str, Any]], batch_size: int) -> list[list[dict[str, Any]]]:
    return [records[index:index + batch_size] for index in range(0, len(records), batch_size)]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> int:
    load_environment()
    scanned_files, scan_summary = scan_cleaned_json_files()
    print_scan_summary(scan_summary)

    if not scanned_files:
        EMBEDDINGS_ROOT.mkdir(parents=True, exist_ok=True)
        FAILED_RECORDS_PATH.write_text("[]\n", encoding="utf-8")
        MANIFEST_PATH.write_text(
            json.dumps(
                {
                    "processed_roles": list(TARGET_ROLES),
                    "total_input_files": 0,
                    "total_output_files": 0,
                    "total_records": 0,
                    "success_count": 0,
                    "failed_count": 0,
                    "generated_at": utc_now(),
                    "output_root": EMBEDDINGS_ROOT.relative_to(PROJECT_ROOT).as_posix(),
                    "files": [],
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return 0

    try:
        base_url, api_key, model_name = ensure_required_environment()
    except RuntimeError as exc:
        print(f"Embedding aborted: {exc}", file=sys.stderr)
        return 2

    embedder = OpenAICompatibleEmbedder(base_url=base_url, api_key=api_key, model_name=model_name)
    failed_records: list[dict[str, Any]] = []
    manifest_files: list[dict[str, Any]] = []
    total_success = 0

    for meta in scanned_files:
        prepared_records = prepare_records(meta.path, meta, failed_records)
        output_rows: list[dict[str, Any]] = []
        source_file = meta.path.relative_to(PROJECT_ROOT).as_posix()
        for batch in batched(prepared_records, DEFAULT_BATCH_SIZE):
            output_rows.extend(split_and_embed(embedder, batch, failed_records, source_file))

        output_path = EMBEDDINGS_ROOT / meta.role / meta.question_type / f"{meta.topic}_embeddings.jsonl"
        write_jsonl(output_path, output_rows)
        manifest_files.append(
            {
                "role": meta.role,
                "type": meta.question_type,
                "topic": meta.topic,
                "input_file": source_file,
                "output_file": output_path.relative_to(PROJECT_ROOT).as_posix(),
                "record_count": len(output_rows),
            }
        )
        total_success += len(output_rows)
        print(
            f"Processed {source_file} -> {output_path.relative_to(PROJECT_ROOT).as_posix()} "
            f"({len(output_rows)} records)"
        )

    EMBEDDINGS_ROOT.mkdir(parents=True, exist_ok=True)
    FAILED_RECORDS_PATH.write_text(
        json.dumps(failed_records, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    manifest = {
        "processed_roles": list(TARGET_ROLES),
        "total_input_files": len(scanned_files),
        "total_output_files": len(manifest_files),
        "total_records": scan_summary["total_records"],
        "success_count": total_success,
        "failed_count": len(failed_records),
        "generated_at": utc_now(),
        "output_root": EMBEDDINGS_ROOT.relative_to(PROJECT_ROOT).as_posix(),
        "files": manifest_files,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
