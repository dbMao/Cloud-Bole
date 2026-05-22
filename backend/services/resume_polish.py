from __future__ import annotations

import asyncio
import re
from copy import deepcopy
from typing import Any, Awaitable, Callable, Dict, List, Literal, TypedDict

from .resume_agent import (
    ResumeDocument,
    _clean_multiline_text,
    _clean_text,
    _compact_history,
    _extract_chat_text,
    _extract_json_object,
    _is_json_mode_not_supported_error,
    _resume_has_meaningful_content,
    build_section_replace_patch,
    normalize_resume_document,
)
from .resume_polish_prompts import build_polish_system_prompt, build_polish_user_prompt


LLMChatGenerate = Callable[..., Awaitable[Any]]
PolishScope = Literal["item", "module", "full_resume"]
PolishMode = Literal["wording_polish", "content_enrichment", "blank_draft_generation", "full_resume_polish"]
EnrichmentLevel = Literal["light", "standard", "strong"]
PolishTone = Literal[
    "professional",
    "concise",
    "results_focused",
    "campus_recruiting",
    "backend_engineer",
    "frontend_engineer",
    "security_engineer",
    "general",
]

BACKEND_MODULE_TO_SECTION = {
    "basic": "personalInfo",
    "personalInfo": "personalInfo",
    "personal_info": "personalInfo",
    "education": "education",
    "internship": "internships",
    "internships": "internships",
    "work": "workExperiences",
    "workExperiences": "workExperiences",
    "work_experiences": "workExperiences",
    "project": "projects",
    "projects": "projects",
    "campus": "campusExperiences",
    "campusExperiences": "campusExperiences",
    "campus_experiences": "campusExperiences",
    "honor": "honors",
    "honors": "honors",
    "skill": "skills",
    "skills": "skills",
}

EXAGGERATION_MARKERS = ("全权负责", "完全负责", "独立负责全部", "行业领先", "大幅提升", "显著提升", "核心主导", "深度主导")
RISKY_SECURITY_MARKERS = ("漏洞利用", "提权", "爆破", "绕过", "免杀", "攻击链", "payload", "weaponize", "exploit")
TECH_TOKEN_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9+.#/\\-]{1,24}")
NUMBER_TOKEN_PATTERN = re.compile(r"\d+(?:\.\d+)?%?")
DATE_TOKEN_PATTERN = re.compile(r"\d{4}[./-]\d{1,2}(?:[./-]\d{1,2})?")
GENERIC_DRAFT_MARKERS = (
    "团队协作能力",
    "学习能力",
    "持续成长",
    "积极完成",
    "责任心强",
    "快速成长",
    "综合能力",
)

BLANK_DRAFT_SAFE_GENERIC_TOKENS = {"Web", "IP"}


class PolishRequestPayload(TypedDict, total=False):
    scope: PolishScope
    targetModule: str
    targetItemId: str
    mode: PolishMode
    enrichmentLevel: EnrichmentLevel
    tone: PolishTone
    userInstruction: str


class PolishDiff(TypedDict):
    fieldPath: str
    before: str | List[str] | None
    after: str | List[str] | None
    reason: str


class ReviewerEdit(TypedDict):
    fieldPath: str
    after: str | List[str]
    reason: str


def _normalize_module_key(value: Any) -> str:
    raw = _clean_text(value)
    return BACKEND_MODULE_TO_SECTION.get(raw, raw)


def _contains_polish_intent(text: str) -> bool:
    return bool(re.search(r"(润色|改写|优化表达|改得更通顺|去口语化|统一语气|统一风格|写得更专业|写得更简洁|丰富一下|展开一点|写完整一点|内容增强|扩写|补充细节|技能写得太单薄|项目太短|实习太短|强化成果表达)", text, flags=re.IGNORECASE))


def _contains_blank_draft_intent(text: str) -> bool:
    return bool(
        re.search(
            r"(AI浠ｅ啓|浠ｅ啓鏈|鏍规嵁宸叉湁淇℃伅鐢熸垚鑽夌ǹ|鐢熸垚鑽夌ǹ|鍐欎竴鐗堣崏绋縚琛ヤ竴鐗堟弿杩皏绌虹櫧瀹炰範|瀹炰範鎻忚堪涓虹┖|宸ヤ綔鎻忚堪涓虹┖)",
            text,
            flags=re.IGNORECASE,
        )
    )


def _contains_blank_draft_intent(text: str) -> bool:
    return bool(
        re.search(
            r"(AI代写|代写本段|根据已有信息生成草稿|生成草稿|补全草稿|空白实习经历代写|空白描述补全|帮我代写这段实习|写一版实习草稿)",
            text,
            flags=re.IGNORECASE,
        )
    )


def _contains_enrichment_intent(text: str) -> bool:
    return bool(re.search(r"(丰富一下|展开一点|写完整一点|内容增强|扩写|补充细节|技能写得太单薄|项目太短|实习太短|STAR|完整 bullet|强化成果表达)", text, flags=re.IGNORECASE))


def _contains_wording_intent(text: str) -> bool:
    return bool(re.search(r"(润色语句|更通顺|改得更通顺|简洁一点|更精炼|去口语化|措辞润色|统一语气|统一风格)", text, flags=re.IGNORECASE))


def _contains_blank_draft_intent(text: str) -> bool:
    return bool(
        re.search(
            r"(AI代写|代写本段|根据已有信息(?:生成|写一版)?.*草稿|生成.*草稿|补全.*草稿|空白实习经历代写|空白项目经历代写|空白描述补全|帮我代写这段实习|帮我代写这段项目|写一版.*实习.*草稿|写一版.*项目.*草稿)",
            text,
            flags=re.IGNORECASE,
        )
    )


def _density_score(value: Any) -> int:
    if isinstance(value, list):
        return sum(_density_score(item) for item in value)
    if isinstance(value, dict):
        return sum(_density_score(item) for item in value.values())
    return len(re.sub(r"\s+", "", str(value or "")))


def _should_default_to_enrichment(target_module: str, source_resume: ResumeDocument) -> bool:
    if target_module == "skills":
        return True
    if target_module == "personalInfo":
        return _density_score(source_resume.get("personalInfo", {}).get("summary", "")) < 48
    if target_module in {"projects", "internships", "workExperiences"}:
        items = source_resume.get(target_module, [])
        return not isinstance(items, list) or not items or _density_score(items[0]) < 120
    return False


def _has_blank_descriptions(item: Any) -> bool:
    if not isinstance(item, dict):
        return True
    return not _normalize_string_list(
        item.get("descriptions")
        or item.get("responsibilities")
        or item.get("highlights")
        or item.get("details")
    )


def _has_blank_draft_context(source_resume: ResumeDocument, history: List[Dict[str, str]] | None = None) -> bool:
    personal_info = source_resume.get("personalInfo", {})
    history_text = "\n".join(
        _clean_multiline_text(item.get("content"))
        for item in history or []
        if isinstance(item, dict) and _clean_multiline_text(item.get("content"))
    )
    return bool(
        source_resume.get("skills")
        or source_resume.get("projects")
        or _clean_text(personal_info.get("jobTarget"))
        or _clean_text(personal_info.get("summary"))
        or _clean_multiline_text(history_text)
    )


def _should_default_to_blank_draft(target_module: str, source_resume: ResumeDocument) -> bool:
    if target_module not in {"projects", "internships", "workExperiences"}:
        return False
    items = source_resume.get(target_module, [])
    if not isinstance(items, list) or not items or not isinstance(items[0], dict):
        return False
    first_item = items[0]
    has_identity = bool(
        _clean_text(first_item.get("name"))
        or _clean_text(first_item.get("company"))
        or _clean_text(first_item.get("role"))
    )
    return has_identity and _has_blank_descriptions(first_item) and _has_blank_draft_context(source_resume)


def _normalize_tone(value: Any, *, scope: PolishScope, target_module: str) -> PolishTone:
    cleaned = _clean_text(value)
    allowed = {
        "professional",
        "concise",
        "results_focused",
        "campus_recruiting",
        "backend_engineer",
        "frontend_engineer",
        "security_engineer",
        "general",
    }
    if cleaned in allowed:
        return cleaned  # type: ignore[return-value]
    if scope == "full_resume":
        return "campus_recruiting"
    if target_module == "skills":
        return "backend_engineer"
    if target_module in {"projects", "internships", "workExperiences"}:
        return "results_focused"
    return "professional"


def _normalize_mode(value: Any, *, user_text: str, target_module: str, source_resume: ResumeDocument) -> PolishMode:
    cleaned = _clean_text(value)
    if cleaned in {"wording_polish", "content_enrichment", "blank_draft_generation", "full_resume_polish"}:
        return cleaned  # type: ignore[return-value]
    if _contains_blank_draft_intent(user_text):
        return "blank_draft_generation"
    if _contains_enrichment_intent(user_text):
        return "content_enrichment"
    if _contains_wording_intent(user_text):
        return "wording_polish"
    if not target_module:
        if "整份" in user_text or "全简历" in user_text or "一键" in user_text:
            return "full_resume_polish"
        return "content_enrichment"
    if _should_default_to_blank_draft(target_module, source_resume):
        return "blank_draft_generation"
    return "content_enrichment" if _should_default_to_enrichment(target_module, source_resume) else "wording_polish"


def _normalize_enrichment_level(value: Any, *, mode: PolishMode, target_module: str) -> EnrichmentLevel:
    cleaned = _clean_text(value)
    if cleaned in {"light", "standard", "strong"}:
        return cleaned  # type: ignore[return-value]
    if mode == "wording_polish":
        return "light"
    if mode == "full_resume_polish":
        return "standard"
    if mode == "blank_draft_generation":
        return "standard"
    if target_module == "skills":
        return "strong"
    return "standard"


def detect_polish_request(user_text: str, source_resume: ResumeDocument) -> PolishRequestPayload | None:
    cleaned = _clean_multiline_text(user_text)
    if not cleaned or (not _contains_polish_intent(cleaned) and not _contains_blank_draft_intent(cleaned)):
        return None
    lowered = cleaned.lower()
    target_module = ""
    scope: PolishScope = "module"
    if any(token in cleaned for token in ("整份简历", "全简历", "整体", "统一一下", "统一语气", "统一风格")):
        scope = "full_resume"
    elif "项目" in cleaned:
        target_module = "projects"
        scope = "item" if any(token in cleaned for token in ("这段", "这一条", "当前项目")) and len(source_resume.get("projects", [])) == 1 else "module"
    elif "实习" in cleaned:
        target_module = "internships"
        scope = "item" if any(token in cleaned for token in ("这段", "这一条", "当前实习")) and len(source_resume.get("internships", [])) == 1 else "module"
    elif any(token in cleaned for token in ("个人总结", "总结", "简介", "summary")):
        target_module = "personalInfo"
    elif "工作" in cleaned:
        target_module = "workExperiences"
    elif "校园" in cleaned:
        target_module = "campusExperiences"
    elif any(token in cleaned for token in ("技能", "能力", "技术栈", "框架")):
        target_module = "skills"
    elif "教育" in cleaned:
        target_module = "education"
    elif any(token in cleaned for token in ("荣誉", "证书", "奖项")):
        target_module = "honors"
    else:
        scope = "full_resume"
    tone: PolishTone = "professional"
    if any(token in lowered for token in ("简洁", "精简", "concise")):
        tone = "concise"
    elif any(token in lowered for token in ("成果", "result", "结果导向")):
        tone = "results_focused"
    elif any(token in lowered for token in ("校招", "campus")):
        tone = "campus_recruiting"
    elif "后端" in cleaned:
        tone = "backend_engineer"
    elif "前端" in cleaned:
        tone = "frontend_engineer"
    elif any(token in lowered for token in ("安全", "security")):
        tone = "security_engineer"
    mode = _normalize_mode("", user_text=cleaned, target_module=target_module, source_resume=source_resume)
    target_item_id = f"{target_module}:0" if scope == "item" and target_module and len(source_resume.get(target_module, [])) == 1 else ""
    return {
        "scope": scope,
        "targetModule": target_module,
        "targetItemId": target_item_id,
        "mode": mode,
        "enrichmentLevel": _normalize_enrichment_level("", mode=mode, target_module=target_module),
        "tone": tone,
        "userInstruction": cleaned,
    }


def _parse_target_index(target_item_id: str) -> int | None:
    cleaned = _clean_text(target_item_id)
    if not cleaned or ":" not in cleaned:
        return None
    try:
        index = int(cleaned.split(":")[-1])
    except ValueError:
        return None
    return index if index >= 0 else None


def _get_value_by_path(document: Dict[str, Any], field_path: str) -> Any:
    if field_path == "personalInfo.summary":
        return document.get("personalInfo", {}).get("summary", "")
    match = re.fullmatch(r"([A-Za-z]+)\[(\d+)\]\.([A-Za-z]+)", field_path)
    if not match:
        raise KeyError(field_path)
    section, raw_index, field_name = match.groups()
    items = document.get(section, [])
    index = int(raw_index)
    if not isinstance(items, list) or index >= len(items) or not isinstance(items[index], dict):
        raise KeyError(field_path)
    return items[index].get(field_name)


def _set_value_by_path(document: Dict[str, Any], field_path: str, value: Any) -> None:
    if field_path == "personalInfo.summary":
        document.setdefault("personalInfo", {})
        document["personalInfo"]["summary"] = value
        return
    match = re.fullmatch(r"([A-Za-z]+)\[(\d+)\]\.([A-Za-z]+)", field_path)
    if not match:
        raise KeyError(field_path)
    section, raw_index, field_name = match.groups()
    items = document.get(section, [])
    index = int(raw_index)
    if not isinstance(items, list) or index >= len(items) or not isinstance(items[index], dict):
        raise KeyError(field_path)
    items[index][field_name] = value


def _get_anchor_record(document: Dict[str, Any], field_path: str) -> Dict[str, Any]:
    if field_path == "personalInfo.summary":
        return document.get("personalInfo", {})
    match = re.fullmatch(r"([A-Za-z]+)\[(\d+)\]\.([A-Za-z]+)", field_path)
    if not match:
        return {}
    section, raw_index, _ = match.groups()
    items = document.get(section, [])
    index = int(raw_index)
    return items[index] if isinstance(items, list) and index < len(items) and isinstance(items[index], dict) else {}


def _serialize_editable_fields(source_resume: ResumeDocument, field_paths: List[str]) -> List[Dict[str, Any]]:
    serialized: List[Dict[str, Any]] = []
    for field_path in field_paths:
        try:
            current_value = _get_value_by_path(source_resume, field_path)
        except KeyError:
            continue
        serialized.append({"fieldPath": field_path, "currentValue": current_value, "anchors": _get_anchor_record(source_resume, field_path)})
    return serialized


def _collect_resume_context_tech_tokens(source_resume: ResumeDocument, history: List[Dict[str, str]] | None = None) -> set[str]:
    tokens: set[str] = set()
    personal_info = source_resume.get("personalInfo", {})
    tokens |= _extract_tech_tokens(
        "\n".join(
            [
                _clean_multiline_text(personal_info.get("jobTarget")),
                _clean_multiline_text(personal_info.get("summary")),
            ]
        )
    )
    for skill in source_resume.get("skills", []) if isinstance(source_resume.get("skills", []), list) else []:
        if isinstance(skill, dict):
            tokens |= _extract_tech_tokens(
                "\n".join(
                    [
                        _clean_multiline_text(skill.get("name")),
                        _clean_multiline_text(skill.get("polishedLabel")),
                        _clean_multiline_text(skill.get("polishedDescription")),
                        "\n".join(_clean_multiline_text(item) for item in skill.get("rawEvidence", []) if _clean_multiline_text(item))
                        if isinstance(skill.get("rawEvidence"), list)
                        else "",
                    ]
                )
            )
    for section in ("projects", "internships", "workExperiences", "campusExperiences"):
        items = source_resume.get(section, [])
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            tokens |= _extract_tech_tokens(
                "\n".join(
                    [
                        _clean_multiline_text(item.get("name")),
                        _clean_multiline_text(item.get("company")),
                        _clean_multiline_text(item.get("organization")),
                        _clean_multiline_text(item.get("role")),
                        _clean_multiline_text(item.get("date")),
                        "\n".join(_normalize_string_list(item.get("descriptions"))),
                    ]
                )
            )
    if history:
        tokens |= _extract_tech_tokens(
            "\n".join(
                _clean_multiline_text(item.get("content"))
                for item in history
                if isinstance(item, dict) and _clean_multiline_text(item.get("content"))
            )
        )
    return tokens


def _resolve_blank_draft_paths(
    source_resume: ResumeDocument,
    *,
    target_module: str,
    scope: PolishScope,
    target_item_id: str,
    history: List[Dict[str, str]] | None = None,
) -> tuple[Any, List[str], List[str]]:
    warnings: List[str] = []
    items = source_resume.get(target_module, [])
    if not isinstance(items, list) or not items:
        return {}, [], ["当前目标模块还没有可代写的条目。"]

    selected_indexes: List[int] = []
    if scope == "item":
        target_index = _parse_target_index(target_item_id)
        if target_index is None or target_index >= len(items):
            return {}, [], ["未找到要代写的目标条目。"]
        selected_indexes = [target_index]
    else:
        selected_indexes = list(range(len(items)))

    if not _has_blank_draft_context(source_resume, history):
        return {}, [], ["这段经历的信息还不够，我先不把它硬拼成草稿。再补一点技能、项目、目标岗位或职责线索，我就能继续往下写。"]

    editable_paths: List[str] = []
    selected_items: List[Dict[str, Any]] = []
    for index in selected_indexes:
        item = items[index]
        if not isinstance(item, dict):
            continue
        if not (
            _clean_text(item.get("name"))
            or _clean_text(item.get("company"))
            or _clean_text(item.get("role"))
        ):
            warnings.append("有一条经历缺少名称或角色信息，我先跳过了。")
            continue
        if not _has_blank_descriptions(item):
            warnings.append("当前条目已经有描述，更适合走内容增强或语句润色。")
            continue
        editable_paths.append(f"{target_module}[{index}].descriptions")
        selected_items.append(item)

    if not editable_paths:
        return {}, [], warnings or ["当前没有符合条件的空白条目可用于代写。"]

    if scope == "item":
        return selected_items[0], editable_paths, warnings
    return selected_items, editable_paths, warnings


def _resolve_target_snapshot(
    source_resume: ResumeDocument,
    request: PolishRequestPayload,
    history: List[Dict[str, str]] | None = None,
) -> tuple[Any, List[str], List[str]]:
    scope = request["scope"]
    target_module = _normalize_module_key(request.get("targetModule"))
    warnings: List[str] = []
    if request.get("mode") == "blank_draft_generation":
        if target_module not in {"projects", "internships", "workExperiences"}:
            return {}, [], ["空白代写当前只支持项目经历、实习经历和工作经历描述。"]
        return _resolve_blank_draft_paths(
            source_resume,
            target_module=target_module,
            scope=scope,
            target_item_id=str(request.get("targetItemId") or ""),
            history=history,
        )
    if scope == "full_resume":
        editable_paths = ["personalInfo.summary"]
        for section in ("projects", "internships", "workExperiences", "campusExperiences"):
            items = source_resume.get(section, [])
            if isinstance(items, list):
                editable_paths.extend(f"{section}[{index}].descriptions" for index in range(len(items)))
        skills = source_resume.get("skills", [])
        if isinstance(skills, list):
            for index in range(len(skills)):
                editable_paths.extend([f"skills[{index}].polishedDescription", f"skills[{index}].polishedLabel"])
        return source_resume, editable_paths, warnings
    if target_module == "personalInfo":
        return source_resume.get("personalInfo", {}), ["personalInfo.summary"], warnings
    if target_module in {"projects", "internships", "workExperiences", "campusExperiences"}:
        items = source_resume.get(target_module, [])
        if not isinstance(items, list) or not items:
            return {}, [], ["当前目标模块还没有可增强的条目。"]
        if scope == "item":
            target_index = _parse_target_index(str(request.get("targetItemId") or ""))
            if target_index is None or target_index >= len(items):
                return {}, [], ["未找到要处理的目标条目。"]
            return items[target_index], [f"{target_module}[{target_index}].descriptions"], warnings
        return items, [f"{target_module}[{index}].descriptions" for index in range(len(items))], warnings
    if target_module == "skills":
        items = source_resume.get("skills", [])
        if not isinstance(items, list) or not items:
            return {}, [], ["当前技能模块还没有可增强的技能项。"]
        if scope == "item":
            target_index = _parse_target_index(str(request.get("targetItemId") or ""))
            if target_index is None or target_index >= len(items):
                return {}, [], ["未找到要处理的目标技能项。"]
            return items[target_index], [f"skills[{target_index}].polishedDescription", f"skills[{target_index}].polishedLabel"], warnings
        editable_paths: List[str] = []
        for index in range(len(items)):
            editable_paths.extend([f"skills[{index}].polishedDescription", f"skills[{index}].polishedLabel"])
        return items, editable_paths, warnings
    if target_module in {"education", "honors"}:
        return source_resume.get(target_module, []), [], ["当前模块以事实字段为主，默认不做自动内容增强。"]
    return {}, [], ["当前请求没有命中可安全增强的模块。"]


def _normalize_string_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return [_clean_text(item) for item in value if _clean_text(item)]
    if isinstance(value, str):
        return [line for line in (_clean_text(item) for item in value.split("\n")) if line]
    return []


def _normalize_after_value(before: Any, after: Any) -> str | List[str] | None:
    if isinstance(before, list):
        normalized = _normalize_string_list(after)
        return normalized if normalized else None
    normalized = _clean_multiline_text(after)
    return normalized or None


def _extract_numbers(value: Any) -> set[str]:
    text = "\n".join(value) if isinstance(value, list) else str(value or "")
    return set(NUMBER_TOKEN_PATTERN.findall(text))


def _extract_dates(value: Any) -> set[str]:
    text = "\n".join(value) if isinstance(value, list) else str(value or "")
    return set(DATE_TOKEN_PATTERN.findall(text))


def _extract_tech_tokens(value: Any) -> set[str]:
    text = "\n".join(value) if isinstance(value, list) else str(value or "")
    return set(TECH_TOKEN_PATTERN.findall(text))


def _contains_exaggeration(value: Any) -> bool:
    text = "\n".join(value) if isinstance(value, list) else str(value or "")
    return any(marker in text for marker in EXAGGERATION_MARKERS)


def _contains_risky_security_content(value: Any) -> bool:
    text = "\n".join(value) if isinstance(value, list) else str(value or "")
    lowered = text.lower()
    return any(marker.lower() in lowered for marker in RISKY_SECURITY_MARKERS)


def _anchor_tech_tokens(source_resume: ResumeDocument, field_path: str) -> set[str]:
    anchors = _get_anchor_record(source_resume, field_path)
    if not anchors:
        return set()
    values: List[str] = []
    for key in ("name", "company", "organization", "role", "date", "polishedLabel", "polishedDescription"):
        values.append(_clean_multiline_text(anchors.get(key)))
    if isinstance(anchors.get("rawEvidence"), list):
        values.extend(_clean_text(item) for item in anchors.get("rawEvidence", []) if _clean_text(item))
    return _extract_tech_tokens("\n".join(values))


def _blank_draft_generic_allow_tokens(source_resume: ResumeDocument, field_path: str) -> set[str]:
    tokens = set(BLANK_DRAFT_SAFE_GENERIC_TOKENS)
    anchor = _get_anchor_record(source_resume, field_path)
    personal_info = source_resume.get("personalInfo", {})
    context = "\n".join(
        [
            _clean_multiline_text(personal_info.get("jobTarget")),
            _clean_multiline_text(personal_info.get("summary")),
            _clean_multiline_text(anchor.get("role")),
            _clean_multiline_text(anchor.get("company")),
            _clean_multiline_text(anchor.get("name")),
            _clean_multiline_text(anchor.get("organization")),
        ]
    ).lower()

    if any(keyword in context for keyword in ("后端", "backend", "java", "spring", "golang", "go")):
        tokens |= {"API", "HTTP", "HTTPS", "IP"}
    if any(keyword in context for keyword in ("前端", "frontend", "vue", "react", "javascript", "typescript")):
        tokens |= {"Web", "HTML", "CSS", "DOM", "UI"}
    if any(keyword in context for keyword in ("测试", "qa", "test")):
        tokens |= {"Web", "API", "IP"}
    if any(keyword in context for keyword in ("安全", "渗透", "security", "pentest")):
        tokens |= {"Web", "API", "HTTP", "HTTPS", "IP", "URL", "DNS", "TCP", "UDP"}
    return tokens


def _looks_like_over_generic_draft(after: Any) -> bool:
    lines = _normalize_string_list(after)
    if not lines:
        return False
    generic_hits = 0
    for line in lines:
        if any(marker in line for marker in GENERIC_DRAFT_MARKERS):
            generic_hits += 1
    return generic_hits >= max(2, len(lines))


def _needs_density_increase(before: Any) -> bool:
    return _density_score(before) < 80


def _adds_meaningful_density(before: Any, after: Any) -> bool:
    before_score = _density_score(before)
    after_score = _density_score(after)
    if before_score == 0:
        return after_score >= 18
    if isinstance(before, list) and isinstance(after, list) and len(after) > len(before):
        return True
    return after_score >= max(before_score + 16, int(before_score * 1.28))


def _describe_field_for_warning(field_path: str, source_resume: ResumeDocument) -> str:
    if field_path == "personalInfo.summary":
        return "个人总结"
    match = re.fullmatch(r"([A-Za-z]+)\[(\d+)\]\.([A-Za-z]+)", field_path)
    if not match:
        return "这部分内容"
    section, _, field_name = match.groups()
    anchor = _get_anchor_record(source_resume, field_path)
    if section == "internships":
        return "这段实习经历" if field_name == "descriptions" else "这段实习内容"
    if section == "projects":
        project_name = _clean_text(anchor.get("name"))
        return f"项目“{project_name}”的描述" if project_name else "这个项目的描述"
    if section == "workExperiences":
        return "这段工作经历" if field_name == "descriptions" else "这段工作内容"
    if section == "campusExperiences":
        return "这段校园经历" if field_name == "descriptions" else "这段校园内容"
    if section == "skills":
        skill_name = _clean_text(anchor.get("name"))
        return f"技能“{skill_name}”" if skill_name else "这个技能"
    return "这部分内容"


def _review_single_edit(
    field_path: str,
    before: Any,
    after: Any,
    *,
    source_resume: ResumeDocument,
    request: PolishRequestPayload,
) -> tuple[bool, List[str]]:
    warnings: List[str] = []
    target_label = _describe_field_for_warning(field_path, source_resume)
    is_blank_draft = request.get("mode") == "blank_draft_generation"
    if before in (None, "", []) and after in (None, "", []):
        return False, warnings
    if before == after:
        return False, warnings
    if before not in (None, "", []) and after in (None, "", []):
        return False, [f"我先没改 {target_label}，因为这次改写把你原来已经写明的信息删掉了。"]

    new_numbers = _extract_numbers(after) - _extract_numbers(before)
    if new_numbers:
        joined = "、".join(sorted(new_numbers))
        return False, [f"我先没改 {target_label}，因为模型补进了你原文里没有明确提到的数字或结果：{joined}。为了避免编造成果，我先拦下来了。"]

    new_dates = _extract_dates(after) - _extract_dates(before)
    if new_dates:
        joined = "、".join(sorted(new_dates))
        return False, [f"我先没改 {target_label}，因为模型补进了你原文里没有写明的时间信息：{joined}。为了避免时间线失真，我先拦下来了。"]

    before_tech = _extract_tech_tokens(before)
    anchor_tech = _anchor_tech_tokens(source_resume, field_path)
    after_tech = _extract_tech_tokens(after)
    allowed_tech = before_tech | anchor_tech
    if request.get("mode") == "blank_draft_generation":
        allowed_tech |= _collect_resume_context_tech_tokens(source_resume)
        allowed_tech |= _blank_draft_generic_allow_tokens(source_resume, field_path)
    new_tech = after_tech - allowed_tech
    if new_tech:
        joined = "、".join(sorted(new_tech))
        return False, [f"我先没改 {target_label}，因为模型补进了你原文里没明确提到的技术词：{joined}。为了避免把没说过的技术写进简历，我先拦下来了。"]
    if before_tech and not before_tech.issubset(after_tech | anchor_tech):
        return False, [f"我先没改 {target_label}，因为这次改写把你原来提到的关键技术信息带丢了。"]

    if _contains_exaggeration(after) and not _contains_exaggeration(before):
        return False, [f"我先没改 {target_label}，因为这次写法有点夸张，容易让简历显得不真实。"]

    if field_path.startswith("skills[") and _contains_risky_security_content(after):
        return False, [f"我先没改 {target_label}，因为这次扩写偏向攻击性操作描述，不适合直接写进简历。"]

    if request.get("mode") in {"content_enrichment", "full_resume_polish"} and _needs_density_increase(before) and not _adds_meaningful_density(before, after):
        return False, [f"我先没改 {target_label}，因为这次基本只是在换词，信息量没有明显变多，不值得作为内容增强版本保留。"]

    return True, warnings


def _review_single_edit_safe(
    field_path: str,
    before: Any,
    after: Any,
    *,
    source_resume: ResumeDocument,
    request: PolishRequestPayload,
) -> tuple[bool, List[str]]:
    warnings: List[str] = []
    target_label = _describe_field_for_warning(field_path, source_resume)
    if before in (None, "", []) and after in (None, "", []):
        return False, warnings
    if before == after:
        return False, warnings
    if before not in (None, "", []) and after in (None, "", []):
        return False, [f"我先没改 {target_label}，因为这次修改把你原来已经写明的信息删掉了。"]

    new_numbers = _extract_numbers(after) - _extract_numbers(before)
    if new_numbers:
        joined = "、".join(sorted(new_numbers))
        return False, [f"我先没改 {target_label}，因为模型补进了你原文里没有明确提到的数字或结果：{joined}。为了避免编造成果，我先拦下来了。"]

    new_dates = _extract_dates(after) - _extract_dates(before)
    if new_dates:
        joined = "、".join(sorted(new_dates))
        return False, [f"我先没改 {target_label}，因为模型补进了你原文里没有写明的时间信息：{joined}。为了避免时间线失真，我先拦下来了。"]

    before_tech = _extract_tech_tokens(before)
    anchor_tech = _anchor_tech_tokens(source_resume, field_path)
    after_tech = _extract_tech_tokens(after)
    allowed_tech = before_tech | anchor_tech
    if request.get("mode") == "blank_draft_generation":
        allowed_tech |= _collect_resume_context_tech_tokens(source_resume)
        allowed_tech |= _blank_draft_generic_allow_tokens(source_resume, field_path)
    new_tech = after_tech - allowed_tech
    if new_tech:
        joined = "、".join(sorted(new_tech))
        if is_blank_draft:
            warnings.append(
                f"{target_label} 这版草稿里带入了现有信息里没有明确写出的技术词：{joined}。"
                "我先保留在候选稿里，你确认这些表述贴合真实经历即可。"
            )
        else:
            return False, [f"我先没改 {target_label}，因为模型补进了你现有信息里没有明确出现的技术词：{joined}。为了避免把没做过的技术写进简历，我先拦下来了。"]
    if before_tech and not before_tech.issubset(after_tech | anchor_tech):
        return False, [f"我先没改 {target_label}，因为这次修改把你原来提到的关键技术信息带丢了。"]

    if _contains_exaggeration(after) and not _contains_exaggeration(before):
        return False, [f"我先没改 {target_label}，因为这次写法有点夸张，放进简历里不够稳妥。"]

    if field_path.startswith("skills[") and _contains_risky_security_content(after):
        return False, [f"我先没改 {target_label}，因为这次扩写偏向攻击性操作描述，不适合直接写进简历。"]

    if request.get("mode") == "blank_draft_generation":
        after_lines = _normalize_string_list(after)
        if len(after_lines) < 3:
            return False, [f"{target_label} 这版草稿还偏短，我先不放进候选稿，避免最后成段信息撑不起来。"]
        if _looks_like_over_generic_draft(after):
            return False, [f"{target_label} 这版草稿还偏泛，我先不放进候选稿，避免看起来像模板化描述。"]

    if request.get("mode") in {"content_enrichment", "full_resume_polish"} and _needs_density_increase(before) and not _adds_meaningful_density(before, after):
        return False, [f"我先没改 {target_label}，因为这次基本只是在换词，信息量没有明显增加，不值得作为内容增强版本保留。"]

    return True, warnings


def _review_polish_payload(
    *,
    source_resume: ResumeDocument,
    request: PolishRequestPayload,
    raw_payload: Dict[str, Any],
    allowed_paths: List[str],
) -> tuple[List[ReviewerEdit], List[str], float]:
    warnings: List[str] = []
    approved: List[ReviewerEdit] = []
    allowed_set = set(allowed_paths)
    raw_edits = raw_payload.get("edits", [])
    if not isinstance(raw_edits, list):
        return approved, ["润色模型返回的 edits 结构无效。"], 0.18

    for item in raw_edits:
        if not isinstance(item, dict):
            continue
        field_path = _clean_text(item.get("fieldPath"))
        if field_path not in allowed_set:
            if field_path:
                warnings.append(f"润色模型试图改写未授权字段 {field_path}，已忽略。")
            continue
        try:
            before_value = _get_value_by_path(source_resume, field_path)
        except KeyError:
            warnings.append(f"未能定位字段 {field_path}，已忽略。")
            continue
        after_value = _normalize_after_value(before_value, item.get("after"))
        if after_value is None:
            continue
        is_valid, edit_warnings = _review_single_edit_safe(field_path, before_value, after_value, source_resume=source_resume, request=request)
        warnings.extend(edit_warnings)
        if not is_valid:
            continue
        reason = _clean_multiline_text(item.get("reason")) or (
            "基于已有信息生成一版保守可信的待确认草稿"
            if request.get("mode") == "blank_draft_generation"
            else "提升信息密度与简历可读性"
            if request.get("mode") in {"content_enrichment", "full_resume_polish"}
            else "优化表达与整体专业度"
        )
        approved.append({"fieldPath": field_path, "after": after_value, "reason": reason[:180]})

    warnings.extend(_clean_text(item) for item in raw_payload.get("warnings", []) if _clean_text(item))
    confidence = max(0.1, 0.95 - 0.12 * len(warnings))
    if request.get("mode") in {"content_enrichment", "blank_draft_generation", "full_resume_polish"} and approved:
        confidence = min(0.98, confidence + 0.02)
    if not approved:
        confidence = min(confidence, 0.34)
    return approved, warnings[:8], round(confidence, 2)


def _build_polished_resume(source_resume: ResumeDocument, edits: List[ReviewerEdit]) -> ResumeDocument:
    next_resume = normalize_resume_document(deepcopy(source_resume))
    for item in edits:
        _set_value_by_path(next_resume, item["fieldPath"], deepcopy(item["after"]))
    return normalize_resume_document(next_resume)


def _build_diffs(source_resume: ResumeDocument, edits: List[ReviewerEdit]) -> List[PolishDiff]:
    diffs: List[PolishDiff] = []
    for item in edits:
        diffs.append(
            {
                "fieldPath": item["fieldPath"],
                "before": deepcopy(_get_value_by_path(source_resume, item["fieldPath"])),
                "after": deepcopy(item["after"]),
                "reason": item["reason"],
            }
        )
    return diffs


def _build_polish_message(*, request: PolishRequestPayload, diffs: List[PolishDiff], warnings: List[str]) -> str:
    scope_label = {"item": "当前条目", "module": "当前模块", "full_resume": "整份简历"}.get(request.get("scope", "module"), "本次处理")
    mode_label = (
        "整份润色"
        if request.get("mode") == "full_resume_polish"
        else "内容增强"
        if request.get("mode") == "content_enrichment"
        else "语句润色"
    )
    if not diffs:
        if warnings:
            return warnings[0]
        return f"{scope_label}暂时没有需要处理的{mode_label}内容。"
    message = f"已生成{scope_label}的{mode_label}候选，共 {len(diffs)} 处可确认 diff，确认后才会写入正式简历。"
    if warnings:
        message += f" 另外有一处我先没采用：{warnings[0]}"
    return message


def _build_polish_message_safe(*, request: PolishRequestPayload, diffs: List[PolishDiff], warnings: List[str]) -> str:
    scope_label = {"item": "当前条目", "module": "当前模块", "full_resume": "整份简历"}.get(request.get("scope", "module"), "本次处理")
    mode_label = {
        "wording_polish": "语句润色",
        "content_enrichment": "内容增强",
        "blank_draft_generation": "代写草稿",
        "full_resume_polish": "整份润色",
    }.get(request.get("mode"), "润色")
    if not diffs:
        if warnings:
            return warnings[0]
        return f"{scope_label}暂时没有可确认的{mode_label}内容。"
    message = f"已生成{scope_label}的{mode_label}候选，共 {len(diffs)} 处可确认 diff，确认后才会写入正式简历。"
    if warnings:
        message += f" 另外有一处我先没采用：{warnings[0]}"
    return message


def _review_single_edit_safe(
    field_path: str,
    before: Any,
    after: Any,
    *,
    source_resume: ResumeDocument,
    request: PolishRequestPayload,
) -> tuple[bool, List[str]]:
    warnings: List[str] = []
    target_label = _describe_field_for_warning(field_path, source_resume)
    is_blank_draft = request.get("mode") == "blank_draft_generation"
    if before in (None, "", []) and after in (None, "", []):
        return False, warnings
    if before == after:
        return False, warnings
    if before not in (None, "", []) and after in (None, "", []):
        return False, [f"我先没改 {target_label}，因为这次修改把你原来已经写明的信息删掉了。"]

    new_numbers = _extract_numbers(after) - _extract_numbers(before)
    if new_numbers:
        joined = "、".join(sorted(new_numbers))
        if is_blank_draft:
            warnings.append(
                f"{target_label} 这版草稿里带入了原文里没有明确写出的数字或结果：{joined}。"
                "我先保留在候选稿里，你确认无误后直接采用就行。"
            )
        else:
            return False, [f"我先没改 {target_label}，因为模型补进了你原文里没有明确提到的数字或结果：{joined}。为了避免编造成果，我先拦下来了。"]

    new_dates = _extract_dates(after) - _extract_dates(before)
    if new_dates:
        joined = "、".join(sorted(new_dates))
        if is_blank_draft:
            warnings.append(
                f"{target_label} 这版草稿里带入了原文里没有写明的时间信息：{joined}。"
                "我先保留在候选稿里，你确认时间线准确就可以直接用。"
            )
        else:
            return False, [f"我先没改 {target_label}，因为模型补进了你原文里没有写明的时间信息：{joined}。为了避免时间线失真，我先拦下来了。"]

    before_tech = _extract_tech_tokens(before)
    anchor_tech = _anchor_tech_tokens(source_resume, field_path)
    after_tech = _extract_tech_tokens(after)
    allowed_tech = before_tech | anchor_tech
    if is_blank_draft:
        allowed_tech |= _collect_resume_context_tech_tokens(source_resume)
        allowed_tech |= _blank_draft_generic_allow_tokens(source_resume, field_path)
    new_tech = after_tech - allowed_tech
    if new_tech:
        joined = "、".join(sorted(new_tech))
        if is_blank_draft:
            warnings.append(
                f"{target_label} 这版草稿里带入了现有信息里没有明确写出的技术词：{joined}。"
                "我先保留在候选稿里，你确认这些表述贴合真实经历即可。"
            )
        else:
            return False, [f"我先没改 {target_label}，因为模型补进了你现有信息里没有明确出现的技术词：{joined}。为了避免把没做过的技术写进简历，我先拦下来了。"]
    if before_tech and not before_tech.issubset(after_tech | anchor_tech):
        return False, [f"我先没改 {target_label}，因为这次修改把你原来提到的关键技术信息带丢了。"]

    if _contains_exaggeration(after) and not _contains_exaggeration(before):
        return False, [f"我先没改 {target_label}，因为这次写法有点夸张，放进简历里不够稳妥。"]

    if field_path.startswith("skills[") and _contains_risky_security_content(after):
        return False, [f"我先没改 {target_label}，因为这次扩写偏向攻击性操作描述，不适合直接写进简历。"]

    if is_blank_draft:
        after_lines = _normalize_string_list(after)
        if len(after_lines) < 3:
            return False, [f"{target_label} 这版草稿还偏短，我先不放进候选稿，避免最后成段信息撑不起来。"]
        if _looks_like_over_generic_draft(after):
            return False, [f"{target_label} 这版草稿还偏泛，我先不放进候选稿，避免看起来像模板化描述。"]

    if request.get("mode") in {"content_enrichment", "full_resume_polish"} and _needs_density_increase(before) and not _adds_meaningful_density(before, after):
        return False, [f"我先没改 {target_label}，因为这次基本只是在换词，信息量没有明显增加，不值得作为内容增强版本保留。"]

    return True, warnings


def _build_polish_message_safe(*, request: PolishRequestPayload, diffs: List[PolishDiff], warnings: List[str]) -> str:
    scope_label = {"item": "当前条目", "module": "当前模块", "full_resume": "整份简历"}.get(request.get("scope", "module"), "本次处理")
    mode_label = {
        "wording_polish": "语句润色",
        "content_enrichment": "内容增强",
        "blank_draft_generation": "代写草稿",
        "full_resume_polish": "整份润色",
    }.get(request.get("mode"), "润色")
    if not diffs:
        if warnings:
            return warnings[0]
        return f"{scope_label}暂时没有可确认的{mode_label}内容。"
    message = f"已生成{scope_label}的{mode_label}候选，共 {len(diffs)} 处可确认 diff，确认后才会写入正式简历。"
    if warnings:
        if request.get("mode") == "blank_draft_generation":
            message += f" 补充提醒：{warnings[0]}"
        else:
            message += f" 另外有一处我先没采用：{warnings[0]}"
    return message


def _polish_module_label(target_module: str | None) -> str:
    return {
        "personalInfo": "个人总结",
        "projects": "项目经历",
        "internships": "实习经历",
        "workExperiences": "工作经历",
        "campusExperiences": "校园经历",
        "skills": "技能模块",
    }.get(_normalize_module_key(target_module), "当前模块")


def _normalize_polish_request(request: Dict[str, Any] | None, *, user_text: str, source_resume: ResumeDocument) -> PolishRequestPayload | None:
    if isinstance(request, dict) and request:
        scope = str(request.get("scope") or "").strip() or "module"
        if scope not in {"item", "module", "full_resume"}:
            scope = "module"
        target_module = _normalize_module_key(request.get("targetModule"))
        mode = _normalize_mode(request.get("mode"), user_text=user_text, target_module=target_module, source_resume=source_resume)
        if scope == "full_resume" and mode == "content_enrichment":
            mode = "full_resume_polish"
        return {
            "scope": scope,  # type: ignore[typeddict-item]
            "targetModule": target_module,
            "targetItemId": _clean_text(request.get("targetItemId")),
            "mode": mode,
            "enrichmentLevel": _normalize_enrichment_level(request.get("enrichmentLevel"), mode=mode, target_module=target_module),
            "tone": _normalize_tone(request.get("tone"), scope=scope, target_module=target_module),
            "userInstruction": _clean_multiline_text(request.get("userInstruction") or user_text),
        }
    return detect_polish_request(user_text, source_resume)


class ResumePolishService:
    def __init__(self, llm_chat: LLMChatGenerate | None = None, model_timeout_seconds: float = 12.0, chat_max_tokens: int = 1800) -> None:
        self._llm_chat = llm_chat
        self._model_timeout_seconds = max(3.0, float(model_timeout_seconds))
        self._chat_max_tokens = max(600, int(chat_max_tokens))

    async def _call_polisher(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        if self._llm_chat is None:
            raise RuntimeError("resume polish model is unavailable")
        last_error: Exception | None = None
        for attempt in range(2):
            try:
                response = await asyncio.wait_for(
                    self._llm_chat(
                        messages=messages,
                        temperature=0.03,
                        max_tokens=self._chat_max_tokens,
                        response_format={"type": "json_object"} if attempt == 0 else None,
                    ),
                    timeout=self._model_timeout_seconds,
                )
                return _extract_json_object(_extract_chat_text(response))
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt == 0 and _is_json_mode_not_supported_error(exc):
                    continue
        error_name = type(last_error).__name__ if last_error else "UnknownError"
        error_detail = str(last_error).strip() if last_error else ""
        raise RuntimeError(f"resume polish failed ({error_name}){f': {error_detail}' if error_detail else ''}")

    def _build_polisher_messages(
        self,
        *,
        source_resume: ResumeDocument,
        request: PolishRequestPayload,
        user_instruction: str,
        target_snapshot: Any,
        editable_paths: List[str],
        target_jd: str,
        history: List[Dict[str, str]] | None,
    ) -> List[Dict[str, str]]:
        return [
            {
                "role": "system",
                "content": build_polish_system_prompt(
                    request["scope"],
                    request["mode"],
                    request.get("targetModule", ""),
                    request["tone"],
                    request["enrichmentLevel"],
                ),
            },
            {
                "role": "user",
                "content": build_polish_user_prompt(
                    scope=request["scope"],
                    mode=request["mode"],
                    enrichment_level=request["enrichmentLevel"],
                    tone=request["tone"],
                    user_instruction=user_instruction,
                    target_module=request.get("targetModule", ""),
                    target_item_id=request.get("targetItemId", ""),
                    editable_fields=_serialize_editable_fields(source_resume, editable_paths),
                    target_snapshot=target_snapshot,
                    source_resume=source_resume,
                    target_jd=_clean_multiline_text(target_jd)[:1800],
                    history=_compact_history(history),
                ),
            },
        ]

    async def _generate_reviewed_edits(
        self,
        *,
        source_resume: ResumeDocument,
        request: PolishRequestPayload,
        user_instruction: str,
        target_snapshot: Any,
        editable_paths: List[str],
        target_jd: str,
        history: List[Dict[str, str]] | None,
    ) -> tuple[List[ReviewerEdit], List[str], float]:
        messages = self._build_polisher_messages(
            source_resume=source_resume,
            request=request,
            user_instruction=user_instruction,
            target_snapshot=target_snapshot,
            editable_paths=editable_paths,
            target_jd=target_jd,
            history=history,
        )
        raw_payload = await self._call_polisher(messages)
        return _review_polish_payload(
            source_resume=source_resume,
            request=request,
            raw_payload=raw_payload,
            allowed_paths=editable_paths,
        )

    async def _generate_full_resume_fallback_edits(
        self,
        *,
        source_resume: ResumeDocument,
        request: PolishRequestPayload,
        target_jd: str,
        history: List[Dict[str, str]] | None,
    ) -> tuple[List[ReviewerEdit], List[str], float]:
        if request.get("scope") != "full_resume":
            return [], [], 0.0

        fallback_requests: List[PolishRequestPayload] = []
        if _resume_has_meaningful_content(source_resume):
            fallback_requests.append(
                {
                    "scope": "module",
                    "targetModule": "personalInfo",
                    "targetItemId": "",
                    "mode": "content_enrichment",
                    "enrichmentLevel": request["enrichmentLevel"],
                    "tone": request["tone"],
                    "userInstruction": "这是整份简历一键润色的自动拆分步骤。请先优化个人总结，让整体定位和语气更专业统一，但不要编造新事实。",
                }
            )

        for module in ("projects", "internships", "workExperiences", "campusExperiences", "skills"):
            items = source_resume.get(module, [])
            if module == "skills":
                if not isinstance(items, list) or not items:
                    continue
            elif not isinstance(items, list) or not items:
                continue
            fallback_requests.append(
                {
                    "scope": "module",
                    "targetModule": module,
                    "targetItemId": "",
                    "mode": "content_enrichment",
                    "enrichmentLevel": request["enrichmentLevel"],
                    "tone": request["tone"],
                    "userInstruction": f"这是整份简历一键润色的自动拆分步骤。请只处理{_polish_module_label(module)}，统一语气并在已有事实内做保守增强，不要新增不存在的经历、实体字段或量化成果。",
                }
            )

        merged_edits: List[ReviewerEdit] = []
        merged_warnings: List[str] = []
        seen_paths: set[str] = set()
        best_confidence = 0.0
        attempted = False

        for module_request in fallback_requests:
            target_snapshot, editable_paths, target_warnings = _resolve_target_snapshot(
                source_resume,
                module_request,
                history=history,
            )
            if not editable_paths:
                continue
            attempted = True
            try:
                approved_edits, review_warnings, confidence = await self._generate_reviewed_edits(
                    source_resume=source_resume,
                    request=module_request,
                    user_instruction=module_request.get("userInstruction", ""),
                    target_snapshot=target_snapshot,
                    editable_paths=editable_paths,
                    target_jd=target_jd,
                    history=history,
                )
            except Exception:  # noqa: BLE001
                merged_warnings.append(f"{_polish_module_label(module_request.get('targetModule'))}这一步暂时没有拿到稳定的润色结果，我已继续尝试其他模块。")
                continue

            merged_warnings.extend(target_warnings)
            merged_warnings.extend(review_warnings)
            best_confidence = max(best_confidence, confidence)
            for edit in approved_edits:
                field_path = _clean_text(edit.get("fieldPath"))
                if not field_path or field_path in seen_paths:
                    continue
                seen_paths.add(field_path)
                merged_edits.append(edit)

        if merged_edits:
            return merged_edits, merged_warnings[:8], max(0.56, round(best_confidence, 2))
        if attempted:
            merged_warnings.insert(0, "我先按整份和分模块两种方式都试过了，但当前简历里可安全统一润色的内容还不够明确。建议先补充更具体的项目职责、实习内容、技能用途或个人总结。")
        return [], merged_warnings[:8], min(best_confidence or 0.26, 0.34)

    async def handle_request(
        self,
        *,
        user_text: str,
        confirmed_resume: ResumeDocument | None = None,
        candidate_resume: ResumeDocument | None = None,
        preview_resume_source: str = "confirmed",
        target_jd: str = "",
        history: List[Dict[str, str]] | None = None,
        polish_request: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        cleaned_text = _clean_multiline_text(user_text)
        if not cleaned_text:
            raise ValueError("user_text is empty")
        created_at = str(int(asyncio.get_event_loop().time() * 1000))
        normalized_confirmed = normalize_resume_document(confirmed_resume)
        normalized_candidate = normalize_resume_document(candidate_resume or normalized_confirmed)
        source_resume = normalized_candidate if preview_resume_source == "candidate" and _resume_has_meaningful_content(normalized_candidate) else normalized_confirmed
        normalized_request = _normalize_polish_request(polish_request, user_text=cleaned_text, source_resume=source_resume)
        if normalized_request is None:
            raise ValueError("current input is not a polish request")
        target_snapshot, editable_paths, target_warnings = _resolve_target_snapshot(
            source_resume,
            normalized_request,
            history=history,
        )
        if not editable_paths:
            return {
                "assistant_message": _build_polish_message_safe(request=normalized_request, diffs=[], warnings=target_warnings),
                "candidate_resume": source_resume if _resume_has_meaningful_content(source_resume) else None,
                "confirmed_resume": normalized_confirmed,
                "candidate_patch": build_section_replace_patch(normalized_confirmed, source_resume),
                "candidate_updated": False,
                "preview_resume_source": "candidate" if candidate_resume else "confirmed",
                "pending_questions": [],
                "warnings": target_warnings,
                "changed_sections": [],
                "source": "model_polish",
                "mode": "polish",
                "polish_candidate": {
                    "id": f"polish_{created_at}",
                    "scope": normalized_request["scope"],
                    "targetModule": normalized_request.get("targetModule"),
                    "targetItemId": normalized_request.get("targetItemId"),
                    "mode": normalized_request["mode"],
                    "enrichmentLevel": normalized_request["enrichmentLevel"],
                    "tone": normalized_request["tone"],
                    "sourceSnapshot": source_resume,
                    "polishedSnapshot": source_resume,
                    "diffs": [],
                    "warnings": target_warnings,
                    "confidence": 0.22,
                    "status": "reviewing",
                    "createdAt": created_at,
                },
                "warning": target_warnings[0] if target_warnings else None,
            }
        approved_edits, review_warnings, confidence = await self._generate_reviewed_edits(
            source_resume=source_resume,
            request=normalized_request,
            user_instruction=normalized_request.get("userInstruction", cleaned_text),
            target_snapshot=target_snapshot,
            editable_paths=editable_paths,
            target_jd=target_jd,
            history=history,
        )
        warnings = target_warnings + review_warnings
        if normalized_request["mode"] == "full_resume_polish" and not approved_edits:
            fallback_edits, fallback_warnings, fallback_confidence = await self._generate_full_resume_fallback_edits(
                source_resume=source_resume,
                request=normalized_request,
                target_jd=target_jd,
                history=history,
            )
            if fallback_edits:
                approved_edits = fallback_edits
                confidence = max(confidence, fallback_confidence)
            warnings.extend(fallback_warnings)
        polished_resume = _build_polished_resume(source_resume, approved_edits)
        candidate_patch = build_section_replace_patch(normalized_confirmed, polished_resume)
        diffs = _build_diffs(source_resume, approved_edits)
        changed_sections = [str(item.get("section", "")).strip() for item in candidate_patch["operations"] if str(item.get("section", "")).strip()]
        candidate_updated = bool(candidate_patch["operations"])
        return {
            "assistant_message": _build_polish_message_safe(request=normalized_request, diffs=diffs, warnings=warnings),
            "candidate_resume": polished_resume if candidate_updated else (source_resume if _resume_has_meaningful_content(source_resume) else None),
            "confirmed_resume": normalized_confirmed,
            "candidate_patch": candidate_patch,
            "candidate_updated": candidate_updated,
            "preview_resume_source": "candidate" if candidate_updated else ("candidate" if candidate_resume else "confirmed"),
            "pending_questions": [],
            "warnings": warnings[:8],
            "changed_sections": changed_sections,
            "source": "model_polish",
            "mode": "polish",
            "polish_candidate": {
                "id": f"polish_{created_at}",
                "scope": normalized_request["scope"],
                "targetModule": normalized_request.get("targetModule"),
                "targetItemId": normalized_request.get("targetItemId"),
                "mode": normalized_request["mode"],
                "enrichmentLevel": normalized_request["enrichmentLevel"],
                "tone": normalized_request["tone"],
                "sourceSnapshot": source_resume,
                "polishedSnapshot": polished_resume,
                "diffs": diffs,
                "warnings": warnings[:8],
                "confidence": confidence,
                "status": "reviewing",
                "createdAt": created_at,
            },
            "warning": warnings[0] if warnings else None,
        }

    def apply_candidate(self, *, confirmed_resume: ResumeDocument | None, polish_candidate: Dict[str, Any] | None, accepted_field_paths: List[str] | None = None) -> Dict[str, Any]:
        if not isinstance(polish_candidate, dict):
            raise ValueError("polish_candidate is required")
        normalized_confirmed = normalize_resume_document(confirmed_resume)
        source_resume = normalize_resume_document(polish_candidate.get("sourceSnapshot"))
        diffs = polish_candidate.get("diffs", [])
        if not isinstance(diffs, list) or not diffs:
            raise ValueError("polish_candidate has no diffs")
        accepted_set = {_clean_text(item) for item in accepted_field_paths if _clean_text(item)} if accepted_field_paths else {_clean_text(item.get("fieldPath")) for item in diffs if isinstance(item, dict) and _clean_text(item.get("fieldPath"))}
        if not accepted_set:
            raise ValueError("accepted_field_paths is empty")
        request: PolishRequestPayload = {
            "scope": polish_candidate.get("scope") or "module",
            "targetModule": _normalize_module_key(polish_candidate.get("targetModule")),
            "targetItemId": _clean_text(polish_candidate.get("targetItemId")),
            "mode": polish_candidate.get("mode") or "wording_polish",
            "enrichmentLevel": polish_candidate.get("enrichmentLevel") or "standard",
            "tone": polish_candidate.get("tone") or "professional",
            "userInstruction": "",
        }
        approved_resume = normalize_resume_document(deepcopy(source_resume))
        applied_diffs: List[PolishDiff] = []
        warnings: List[str] = []
        for diff in diffs:
            if not isinstance(diff, dict):
                continue
            field_path = _clean_text(diff.get("fieldPath"))
            if field_path not in accepted_set:
                continue
            before_value = _get_value_by_path(source_resume, field_path)
            after_value = _normalize_after_value(before_value, diff.get("after"))
            if after_value is None:
                continue
            is_valid, edit_warnings = _review_single_edit_safe(field_path, before_value, after_value, source_resume=source_resume, request=request)
            warnings.extend(edit_warnings)
            if not is_valid:
                continue
            _set_value_by_path(approved_resume, field_path, deepcopy(after_value))
            applied_diffs.append({"fieldPath": field_path, "before": deepcopy(before_value), "after": deepcopy(after_value), "reason": _clean_multiline_text(diff.get("reason")) or "接受润色候选。"})
        if not applied_diffs:
            raise ValueError("no valid polish diffs to apply")
        next_confirmed = normalize_resume_document(approved_resume)
        applied_patch = build_section_replace_patch(normalized_confirmed, next_confirmed)
        changed_sections = [str(item.get("section", "")).strip() for item in applied_patch["operations"] if str(item.get("section", "")).strip()]
        return {
            "assistant_message": f"已确认 {len(applied_diffs)} 处修改，并写入正式简历。",
            "confirmed_resume": next_confirmed,
            "applied_patch": applied_patch,
            "applied_diffs": applied_diffs,
            "changed_sections": changed_sections,
            "warnings": warnings[:8],
            "source": "polish_apply",
        }


__all__ = ["PolishDiff", "PolishRequestPayload", "ResumePolishService", "detect_polish_request"]
