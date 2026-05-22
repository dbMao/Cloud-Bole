from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

from backend.config import PROJECT_ROOT


@dataclass(frozen=True)
class FallbackQuestionBankItem:
    id: str
    role: str
    category: str
    difficulty: str
    tags: List[str]
    question: str
    answer_points: List[str]
    follow_up: List[str]
    source_path: str


ROLE_FOLDER_ALIASES = {
    "frontend_development": "frontend_development",
    "frontend": "frontend_development",
    "web_frontend": "frontend_development",
    "web frontend": "frontend_development",
    "前端": "frontend_development",
    "前端开发": "frontend_development",
    "前端开发工程师": "frontend_development",
    "web前端": "frontend_development",
    "web 前端": "frontend_development",
    "后端开发": "java",
    "后端开发工程师": "java",
    "java": "java",
    "java backend": "java",
    "database": "database",
    "数据库": "database",
    "数据库工程师": "database",
    "dba": "database",
    "data_warehouse": "data_warehouse",
    "数仓": "data_warehouse",
    "数仓开发": "data_warehouse",
    "数据仓库": "data_warehouse",
    "数据开发": "data_warehouse",
    "数据仓库工程师": "data_warehouse",
    "cybersecurity": "cybersecurity",
    "cybersec": "cybersecurity",
    "security": "cybersecurity",
    "安全": "cybersecurity",
    "安全工程师": "cybersecurity",
    "渗透测试工程师": "cybersecurity",
    "网络安全": "cybersecurity",
    "php": "php",
    "cpp": "cpp",
    "c++": "cpp",
}

QUESTION_BLOCK_RE = re.compile(r"(?m)^##\s+(Q\d{3})\s*$")
SECTION_RE = re.compile(r"(?m)^###\s+(question|answer_points|follow_up)\s*$")


def _normalize_text(value: object) -> str:
    return " ".join(str(value or "").replace("\r\n", "\n").replace("\r", "\n").split()).strip()


def _extract_terms(text: str) -> list[str]:
    lowered = _normalize_text(text).lower()
    english_terms = re.findall(r"[a-z0-9_+#.-]{2,32}", lowered)
    chinese_terms = re.findall(r"[\u4e00-\u9fff]{2,8}", text)
    terms: list[str] = []
    seen: set[str] = set()
    for term in [lowered, *english_terms, *chinese_terms]:
        cleaned = term.strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        terms.append(cleaned)
    return terms


def _split_tags(value: str) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()
    for part in re.split(r"[,，]", value):
        cleaned = _normalize_text(part)
        lowered = cleaned.casefold()
        if not cleaned or lowered in seen:
            continue
        seen.add(lowered)
        tags.append(cleaned)
    return tags


def _normalize_bullets(value: str) -> list[str]:
    lines: list[str] = []
    for raw_line in value.replace("\r\n", "\n").replace("\r", "\n").splitlines():
        cleaned = re.sub(r"^\s*[-*]\s*", "", raw_line).strip()
        if cleaned:
            lines.append(cleaned)
    return lines


def _coalesce_role_folder(target_role: str, question_bank_root: Path) -> str | None:
    lowered = _normalize_text(target_role).lower()
    direct = ROLE_FOLDER_ALIASES.get(lowered)
    if direct and (question_bank_root / direct).exists():
        return direct

    for alias, folder in ROLE_FOLDER_ALIASES.items():
        if alias and alias in lowered and (question_bank_root / folder).exists():
            return folder

    slug = re.sub(r"[^a-z0-9_]+", "_", lowered).strip("_")
    if slug and (question_bank_root / slug).exists():
        return slug
    return None


class InterviewPredictionFallbackQuestionBank:
    def __init__(self, root: Path | None = None) -> None:
        self._root = root or (PROJECT_ROOT / "interview_system" / "question_bank")
        self._cache: dict[str, list[FallbackQuestionBankItem]] = {}

    def role_items(self, target_role: str) -> list[FallbackQuestionBankItem]:
        folder = _coalesce_role_folder(target_role, self._root)
        if not folder:
            return []
        if folder not in self._cache:
            self._cache[folder] = self._load_role_items(folder)
        return list(self._cache.get(folder, []))

    def search(self, target_role: str, query_text: str, *, limit: int) -> list[FallbackQuestionBankItem]:
        items = self.role_items(target_role)
        if not items:
            return []

        cleaned_query = _normalize_text(query_text)
        if not cleaned_query:
            return items[:limit]

        query_terms = _extract_terms(cleaned_query)
        scored: list[tuple[float, FallbackQuestionBankItem]] = []
        for item in items:
            blob = " ".join(
                [
                    item.question,
                    " ".join(item.tags),
                    " ".join(item.answer_points),
                    " ".join(item.follow_up),
                    item.category,
                    item.difficulty,
                ]
            )
            lowered_blob = blob.lower()
            score = 0.0
            for term in query_terms:
                if term in lowered_blob:
                    score += 1.0 if len(term) <= 8 else 1.6
            if item.difficulty == "medium":
                score += 0.08
            if item.category == "scenario":
                score += 0.06
            if score > 0:
                scored.append((score, item))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        ranked = [item for _, item in scored]
        if ranked:
            return ranked[:limit]
        return items[:limit]

    def _load_role_items(self, folder: str) -> list[FallbackQuestionBankItem]:
        role_root = self._root / folder
        if not role_root.exists():
            return []

        ordered_files = [
            role_root / "01_technical" / "easy.md",
            role_root / "01_technical" / "medium.md",
            role_root / "01_technical" / "hard.md",
            role_root / "03_scenario" / "easy.md",
            role_root / "03_scenario" / "medium.md",
            role_root / "03_scenario" / "hard.md",
            role_root / "04_behavioral" / "easy.md",
            role_root / "04_behavioral" / "medium.md",
            role_root / "04_behavioral" / "hard.md",
        ]

        items: list[FallbackQuestionBankItem] = []
        for path in ordered_files:
            if not path.exists():
                continue
            items.extend(self._parse_markdown_file(path))
        return items

    def _parse_markdown_file(self, path: Path) -> list[FallbackQuestionBankItem]:
        text = path.read_text(encoding="utf-8")
        matches = list(QUESTION_BLOCK_RE.finditer(text))
        if not matches:
            return []

        items: list[FallbackQuestionBankItem] = []
        for index, match in enumerate(matches):
            start = match.end()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            item_id = match.group(1)
            block = text[start:end].strip()
            item = self._parse_question_block(item_id, block, path)
            if item is not None:
                items.append(item)
        return items

    def _parse_question_block(
        self,
        item_id: str,
        block: str,
        path: Path,
    ) -> FallbackQuestionBankItem | None:
        metadata: dict[str, str] = {}
        metadata_match = re.match(
            r"\s*\* role:\s*(?P<role>[^\n]+)\n"
            r"\s*\* category:\s*(?P<category>[^\n]+)\n"
            r"\s*\* difficulty:\s*(?P<difficulty>[^\n]+)\n"
            r"\s*\* tags:\s*(?P<tags>[^\n]+)\n+",
            block,
        )
        if not metadata_match:
            return None

        metadata.update({key: _normalize_text(value) for key, value in metadata_match.groupdict().items()})
        body = block[metadata_match.end() :].strip()
        sections = SECTION_RE.split(body)
        if not sections:
            return None

        parsed_sections: dict[str, str] = {}
        for idx in range(1, len(sections), 2):
            name = sections[idx].strip().lower()
            value = sections[idx + 1].strip() if idx + 1 < len(sections) else ""
            parsed_sections[name] = value

        question = _normalize_text(parsed_sections.get("question"))
        answer_points = _normalize_bullets(parsed_sections.get("answer_points", ""))
        follow_up = _normalize_bullets(parsed_sections.get("follow_up", ""))
        if not question or not answer_points:
            return None

        return FallbackQuestionBankItem(
            id=item_id,
            role=metadata.get("role", ""),
            category=metadata.get("category", ""),
            difficulty=metadata.get("difficulty", ""),
            tags=_split_tags(metadata.get("tags", "")),
            question=question,
            answer_points=answer_points,
            follow_up=follow_up,
            source_path=path.as_posix(),
        )
