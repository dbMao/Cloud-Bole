from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv(*args: Any, **kwargs: Any) -> bool:
        return False

try:
    from openai import OpenAI
except ImportError as exc:  # pragma: no cover
    OpenAI = None  # type: ignore[assignment]
    OPENAI_IMPORT_ERROR = exc
else:
    OPENAI_IMPORT_ERROR = None

try:
    from tqdm import tqdm
except ImportError:  # pragma: no cover
    def tqdm(iterable: Iterable[Any], **_: Any) -> Iterable[Any]:
        return iterable


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_INPUT_DIR = PROJECT_ROOT / "RAG" / "data" / "bronze_raw" / "frontend"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "RAG" / "data" / "silver_clean" / "frontend_qa_database.json"

DEFAULT_BASE_URL = os.getenv("BASE_URL") or os.getenv("SF_API_BASE") or "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_MODEL_NAME = os.getenv("MODEL_NAME") or os.getenv("SF_LLM_MODEL") or "doubao-seed-2-0-mini-260215"

MIN_CHUNK_LENGTH = 20
MAX_CHUNK_CHARS = 4000
REQUEST_INTERVAL_SECONDS = 0.25
API_TIMEOUT_SECONDS = 90

TITLE_SPLIT_PATTERN = re.compile(r"(?m)(?=^(?:#|##|###)\s+)")
LEADING_JSON_FENCE_PATTERN = re.compile(r"^\s*```(?:json)?\s*", re.IGNORECASE)
TRAILING_JSON_FENCE_PATTERN = re.compile(r"\s*```\s*$", re.IGNORECASE)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean noisy markdown interview notes into structured QA JSON.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR, help="Directory containing markdown files.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH, help="Output JSON path.")
    parser.add_argument("--domain", default="frontend", help="Knowledge domain hint for the prompt, e.g. frontend/java/cybersec.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="OpenAI-compatible base URL.")
    parser.add_argument("--model", default=DEFAULT_MODEL_NAME, help="Chat model ID.")
    parser.add_argument("--dry-run", action="store_true", help="Only scan files and split chunks without calling the LLM.")
    parser.add_argument("--start-file-index", type=int, default=0, help="Start index in the sorted markdown file list.")
    parser.add_argument("--max-files", type=int, default=0, help="Optional limit for files to process. 0 means no limit.")
    parser.add_argument("--max-chunks-per-file", type=int, default=0, help="Optional limit for chunks per file. 0 means no limit.")
    parser.add_argument("--interval-seconds", type=float, default=REQUEST_INTERVAL_SECONDS, help="Sleep interval between API calls.")
    return parser.parse_args()


def resolve_api_key() -> str:
    candidate_keys = [
        os.getenv("API_KEY", ""),
        os.getenv("OPENAI_API_KEY", ""),
        os.getenv("SF_API_KEY", ""),
    ]
    placeholder_markers = ("your_api_key", "your-api-key", "replace_me", "placeholder", "example")

    for raw_key in candidate_keys:
        api_key = raw_key.strip().strip('"').strip("'")
        if not api_key:
            continue
        if any(marker in api_key.lower() for marker in placeholder_markers):
            continue
        return api_key
    raise RuntimeError("No valid API key found. Set API_KEY or OPENAI_API_KEY before running the washer.")


def build_system_prompt(domain: str) -> str:
    cleaned_domain = domain.strip() or "technical"
    return (
        "You are a senior technical interviewer and data-cleaning specialist. "
        f"Your task is to denoise raw {cleaned_domain} markdown interview notes and convert them into high-quality interview QA pairs.\n"
        "Rules:\n"
        "1. Remove navigation text, ads, author bios, boilerplate, link lists, duplicated content, markdown clutter, and casual filler.\n"
        "2. Keep only real technical interview questions and answers.\n"
        "3. If the source only contains a question but no answer, write a concise professional standard answer yourself.\n"
        "4. Reject pure noise by returning an empty JSON array [].\n"
        "5. Output must be strict JSON only with this shape:\n"
        '[{"question":"...", "standard_answer":"...", "tags":["..."]}]'
    )


def collect_markdown_files(input_dir: Path) -> List[Path]:
    if not input_dir.exists() or not input_dir.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")
    return sorted(path for path in input_dir.rglob("*.md") if path.is_file())


def read_markdown_file(file_path: Path) -> str:
    encodings = ["utf-8", "utf-8-sig", "gb18030", "gbk"]
    for encoding in encodings:
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("unknown", b"", 0, 1, f"Cannot decode file: {file_path}")


def normalize_text(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    normalized = re.sub(r"[ \t]+\n", "\n", normalized)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized)
    normalized = re.sub(r"[ \t]{2,}", " ", normalized)
    return normalized.strip()


def split_large_chunk(chunk: str, max_chars: int) -> List[str]:
    paragraphs = [part.strip() for part in re.split(r"\n{2,}", chunk) if part.strip()]
    if not paragraphs:
        return []

    result: List[str] = []
    current_parts: List[str] = []
    current_length = 0

    for paragraph in paragraphs:
        paragraph_length = len(paragraph)
        if paragraph_length > max_chars:
            if current_parts:
                result.append("\n\n".join(current_parts))
                current_parts = []
                current_length = 0
            for start in range(0, paragraph_length, max_chars):
                sub_chunk = paragraph[start : start + max_chars].strip()
                if sub_chunk:
                    result.append(sub_chunk)
            continue

        projected_length = current_length + paragraph_length + (2 if current_parts else 0)
        if current_parts and projected_length > max_chars:
            result.append("\n\n".join(current_parts))
            current_parts = [paragraph]
            current_length = paragraph_length
        else:
            current_parts.append(paragraph)
            current_length = projected_length

    if current_parts:
        result.append("\n\n".join(current_parts))
    return result


def split_markdown_into_chunks(raw_text: str, max_chars: int = MAX_CHUNK_CHARS) -> List[str]:
    normalized = normalize_text(raw_text)
    if not normalized:
        return []

    if TITLE_SPLIT_PATTERN.search(normalized):
        initial_chunks = re.split(TITLE_SPLIT_PATTERN, normalized)
    else:
        initial_chunks = [normalized]

    final_chunks: List[str] = []
    for chunk in initial_chunks:
        cleaned_chunk = normalize_text(chunk)
        if not cleaned_chunk:
            continue
        if len(cleaned_chunk) > max_chars:
            final_chunks.extend(split_large_chunk(cleaned_chunk, max_chars))
        else:
            final_chunks.append(cleaned_chunk)

    return [
        chunk
        for chunk in final_chunks
        if len(re.sub(r"\s+", "", chunk)) >= MIN_CHUNK_LENGTH
    ]


def strip_json_fence(text: str) -> str:
    cleaned = text.strip()
    cleaned = LEADING_JSON_FENCE_PATTERN.sub("", cleaned)
    cleaned = TRAILING_JSON_FENCE_PATTERN.sub("", cleaned)
    return cleaned.strip()


def extract_json_array_text(text: str) -> str:
    cleaned = strip_json_fence(text)
    start = cleaned.find("[")
    end = cleaned.rfind("]")
    if start == -1 or end == -1 or end < start:
        return cleaned
    return cleaned[start : end + 1].strip()


def normalize_item(raw_item: Dict[str, Any]) -> Dict[str, Any] | None:
    question = normalize_text(str(raw_item.get("question", "")))
    standard_answer = normalize_text(str(raw_item.get("standard_answer", "")))
    raw_tags = raw_item.get("tags", [])

    if isinstance(raw_tags, str):
        tags = [normalize_text(raw_tags)] if normalize_text(raw_tags) else []
    elif isinstance(raw_tags, list):
        tags = [normalize_text(str(tag)) for tag in raw_tags if normalize_text(str(tag))]
    else:
        tags = []

    if not question or not standard_answer:
        return None

    return {
        "question": question,
        "standard_answer": standard_answer,
        "tags": tags,
    }


def parse_llm_response(raw_content: str) -> List[Dict[str, Any]]:
    json_text = extract_json_array_text(raw_content)
    parsed = json.loads(json_text)
    if not isinstance(parsed, list):
        raise ValueError("Model response is not a JSON array.")

    normalized_items: List[Dict[str, Any]] = []
    for raw_item in parsed:
        if not isinstance(raw_item, dict):
            continue
        item = normalize_item(raw_item)
        if item is not None:
            normalized_items.append(item)
    return normalized_items


def build_client(base_url: str) -> OpenAI:
    if OpenAI is None:
        raise RuntimeError(f"openai package is unavailable: {OPENAI_IMPORT_ERROR}")
    api_key = resolve_api_key()
    return OpenAI(api_key=api_key, base_url=base_url, timeout=API_TIMEOUT_SECONDS)


def call_llm(client: OpenAI, model_name: str, system_prompt: str, chunk_text: str) -> List[Dict[str, Any]]:
    response = client.chat.completions.create(
        model=model_name,
        temperature=0.2,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    "Process the following raw markdown interview notes and return strict JSON only.\n\n"
                    f"{chunk_text}"
                ),
            },
        ],
    )
    raw_content = response.choices[0].message.content or "[]"
    return parse_llm_response(raw_content)


def dedupe_results(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    deduped: List[Dict[str, Any]] = []
    seen = set()
    for item in items:
        signature = (
            normalize_text(item.get("question", "")),
            normalize_text(item.get("standard_answer", "")),
        )
        if signature in seen:
            continue
        seen.add(signature)
        deduped.append(item)
    return deduped


def save_results(all_items: List[Dict[str, Any]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_output_path = output_path.with_suffix(output_path.suffix + ".tmp")
    temp_output_path.write_text(json.dumps(all_items, ensure_ascii=False, indent=2), encoding="utf-8")
    temp_output_path.replace(output_path)


def load_existing_results(output_path: Path) -> List[Dict[str, Any]]:
    if not output_path.exists():
        return []
    try:
        payload = json.loads(output_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise RuntimeError(f"Cannot parse existing output JSON: {output_path} | {exc}") from exc
    if not isinstance(payload, list):
        raise RuntimeError(f"Existing output is not a JSON array: {output_path}")
    items = [item for item in payload if isinstance(item, dict)]
    normalized = [normalize_item(item) for item in items]
    return dedupe_results([item for item in normalized if item is not None])


def process_single_file(
    *,
    client: OpenAI,
    model_name: str,
    system_prompt: str,
    file_path: Path,
    interval_seconds: float,
    max_chunks_per_file: int,
) -> List[Dict[str, Any]]:
    all_items_for_file: List[Dict[str, Any]] = []

    try:
        raw_text = read_markdown_file(file_path)
        chunks = split_markdown_into_chunks(raw_text)
    except Exception as exc:
        print(f"[Error] Failed to read or split file: {file_path} | {exc}")
        return all_items_for_file

    if max_chunks_per_file > 0:
        chunks = chunks[:max_chunks_per_file]

    if not chunks:
        print(f"[Info] No valid chunks found, skipped: {file_path}")
        return all_items_for_file

    chunk_progress = tqdm(
        chunks,
        total=len(chunks),
        desc=file_path.name[:28],
        unit="chunk",
        leave=False,
        dynamic_ncols=True,
    )

    for chunk_index, chunk_text in enumerate(chunk_progress, start=1):
        chunk_progress.set_postfix_str(f"{chunk_index}/{len(chunks)}", refresh=False)
        try:
            items = call_llm(client, model_name, system_prompt, chunk_text)
            all_items_for_file.extend(items)
            time.sleep(interval_seconds)
        except Exception as exc:
            print(f"[Error] Chunk failed: file={file_path.name} chunk={chunk_index}/{len(chunks)} | {exc}")
            continue

    return all_items_for_file


def run_dry_mode(files: List[Path], max_files: int, max_chunks_per_file: int) -> int:
    total_chunks = 0
    selected_files = files[:max_files] if max_files > 0 else files
    for file_path in selected_files:
        raw_text = read_markdown_file(file_path)
        chunks = split_markdown_into_chunks(raw_text)
        if max_chunks_per_file > 0:
            chunks = chunks[:max_chunks_per_file]
        total_chunks += len(chunks)
        print(f"[DryRun] {file_path.name}: {len(chunks)} chunks")
    print(f"[DryRun] Files: {len(selected_files)} | Total chunks: {total_chunks}")
    return total_chunks


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    args = parse_args()

    try:
        files = collect_markdown_files(args.input_dir)
    except Exception as exc:
        print(f"[Fatal] Input directory error: {exc}")
        sys.exit(1)

    if args.start_file_index > 0:
        files = files[args.start_file_index :]
    if args.max_files > 0:
        files = files[: args.max_files]

    if not files:
        print(f"[Fatal] No markdown files found under: {args.input_dir}")
        sys.exit(1)

    print(f"[Info] Input directory: {args.input_dir}")
    print(f"[Info] Markdown files found: {len(files)}")
    print(f"[Info] Output path: {args.output}")

    if args.dry_run:
        run_dry_mode(files, max_files=0, max_chunks_per_file=args.max_chunks_per_file)
        return

    try:
        client = build_client(args.base_url)
    except Exception as exc:
        print(f"[Fatal] Failed to initialize LLM client: {exc}")
        sys.exit(1)

    system_prompt = build_system_prompt(args.domain)
    try:
        all_results = load_existing_results(args.output)
    except Exception as exc:
        print(f"[Fatal] Failed to load existing output: {exc}")
        sys.exit(1)
    if all_results:
        print(f"[Info] Loaded existing output items: {len(all_results)}")
    file_progress = tqdm(files, desc="Processing markdown files", unit="file", dynamic_ncols=True)

    for file_path in file_progress:
        file_progress.set_postfix_str(file_path.name[:40], refresh=False)
        items = process_single_file(
            client=client,
            model_name=args.model,
            system_prompt=system_prompt,
            file_path=file_path,
            interval_seconds=args.interval_seconds,
            max_chunks_per_file=args.max_chunks_per_file,
        )
        all_results.extend(items)
        all_results = dedupe_results(all_results)
        save_results(all_results, args.output)
        print(
            f"[Checkpoint] {file_path.name} | new_items={len(items)} | accumulated={len(all_results)}"
        )

    print(f"[Done] Extracted {len(all_results)} QA items.")
    print(f"[Done] Saved to: {args.output}")


if __name__ == "__main__":
    main()
