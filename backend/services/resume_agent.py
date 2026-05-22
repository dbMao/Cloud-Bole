from __future__ import annotations

import asyncio
import json
import logging
import re
from copy import deepcopy
from typing import Any, AsyncIterator, Awaitable, Callable, Dict, Iterable, List, Literal, TypedDict


ResumeDocument = Dict[str, Any]
LLMChatGenerate = Callable[..., Awaitable[Any]]
LLMChatStreamGenerate = Callable[..., AsyncIterator[str]]
PreviewResumeSource = Literal["candidate", "confirmed"]
SkillCategory = Literal["language", "framework", "database", "tool", "security", "platform", "other"]
SkillSource = Literal["user_input", "ai_extracted"]
StreamEvent = Dict[str, Any]

logger = logging.getLogger(__name__)


class SkillItem(TypedDict, total=False):
    id: str
    name: str
    rawText: str
    displayText: str
    normalizedText: str | None
    category: SkillCategory
    rawEvidence: List[str]
    polishedLabel: str | None
    polishedDescription: str | None
    source: SkillSource
    confidence: float

SECTION_KEYS = (
    "personalInfo",
    "education",
    "internships",
    "workExperiences",
    "projects",
    "campusExperiences",
    "honors",
    "skills",
)

GENERIC_SUMMARY_PHRASES = (
    "持续成长",
    "学习能力",
    "团队协作",
    "沟通能力",
    "抗压能力",
    "责任心",
    "执行力",
    "结果导向",
    "快速学习",
    "自驱力",
    "逻辑清晰",
)

ENTITY_PREFIX_PATTERNS = (
    r"^(?:项目名称|项目名|项目|公司名称|公司|学校名称|学校|组织名称|组织|奖项名称|奖项|证书名称|证书|岗位名称|岗位|职位名称|职位|专业名称|专业|角色|担任角色)\s*[:：]\s*",
    r"^(?:一是|二是|三是|四是|首先|其次|最后|另外|其一|其二|其三)\s*",
)

DATE_RANGE_SEPARATORS = ("-", "~", "—", "至", "到")

SKILL_LIKE_MARKERS = (
    "python",
    "java",
    "c++",
    "cpp",
    "c#",
    "go",
    "rust",
    "php",
    "vue",
    "react",
    "typescript",
    "javascript",
    "mysql",
    "postgresql",
    "redis",
    "docker",
    "kubernetes",
    "linux",
    "fastapi",
    "spring",
    "django",
    "flask",
    "git",
    "burp",
    "nmap",
    "wireshark",
    "sqlmap",
    "owasp",
    "xss",
    "csrf",
    "shell",
    "bash",
    "powershell",
    "\u811a\u672c",
    "\u7b97\u6cd5",
    "\u7f16\u7a0b",
    "\u5f00\u53d1",
    "\u540e\u7aef",
    "\u524d\u7aef",
    "\u7f51\u7edc\u5b89\u5168",
    "\u6e17\u900f",
    "\u6f0f\u6d1e",
    "\u6293\u5305",
    "\u8bf7\u6c42\u5206\u6790",
    "\u73af\u5883\u64cd\u4f5c",
    "\u547d\u4ee4",
    "\u5927\u6a21\u578b",
    "agent",
    "\u63d0\u793a\u8bcd",
    "\u81ea\u52a8\u5316",
)

HONOR_LIKE_MARKERS = (
    "奖",
    "证书",
    "认证",
    "竞赛",
    "大赛",
    "一等奖",
    "二等奖",
    "三等奖",
    "cfa",
    "pmp",
    "cisp",
    "cissp",
    "pat",
    "cet",
    "软考",
)

NON_SKILL_STATEMENT_PATTERN = re.compile(
    r"(?:\u5173\u4e8e(?:\u9879\u76ee|\u5b9e\u4e60|\u5de5\u4f5c|\u6559\u80b2|\u6821\u56ed|\u8363\u8a89|\u57fa\u672c\u4fe1\u606f)|"
    r"\u9879\u76ee\u7ecf\u5386|\u5b9e\u4e60\u7ecf\u5386|\u5de5\u4f5c\u7ecf\u5386|\u6559\u80b2\u7ecf\u5386|\u6821\u56ed\u7ecf\u5386|"
    r"\u8363\u8a89\u8bc1\u4e66|\u9879\u76ee\u540d\u79f0|\u9879\u76ee\u89d2\u8272|\u9879\u76ee\u65f6\u95f4|"
    r"\u516c\u53f8|\u5b66\u6821|\u4e13\u4e1a|\u5b66\u5386|\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|"
    r"\u5c31\u8bfb\u4e8e|\u6bd5\u4e1a\u4e8e|\u7535\u8bdd|\u90ae\u7bb1|\u76ee\u6807\u5c97\u4f4d|\u76ee\u6807\u57ce\u5e02|"
    r"\u6c42\u804c\u610f\u5411|\u8054\u7cfb\u65b9\u5f0f|\u53c2\u52a0\u4e86|\u53c2\u52a0\u8fc7|\u6211\u6709\u4e00\u6bb5\u5b9e\u4e60\u7ecf\u5386|"
    r"\u62c5\u4efb|\u5956\u9879|\u8bc1\u4e66|\u8ba4\u8bc1|\u83b7\u5f97\u8fc7|\u83b7\u5f97\u4e86|\u83b7\u5f97)",
    flags=re.IGNORECASE,
)

SKILL_SENTENCE_VERB_PATTERN = re.compile(
    r"(?:\u719f\u6089|\u638c\u63e1|\u4e86\u89e3|\u660e\u767d|\u4f1a\u4f7f\u7528|\u4f1a\u7528|\u53ef\u4ee5\u4f7f\u7528|\u53ef\u4ee5\u7528|\u80fd\u7528|\u64c5\u957f|\u5177\u5907|\u80fd\u591f\u4f7f\u7528|familiar with|experienced with|skilled in)",
    flags=re.IGNORECASE,
)

ORGANIZATION_HINTS = (
    "学生会",
    "社团",
    "协会",
    "实验室",
    "班级",
    "团委",
    "志愿者",
    "学院",
    "部门",
)

PROJECT_HINTS = (
    "系统",
    "平台",
    "项目",
    "小程序",
    "网站",
    "app",
    "工具",
    "中台",
)

GENERIC_PROJECT_TITLES = (
    "项目",
    "项目经历",
    "项目经验",
    "经历",
    "经验",
)


def _clean_text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _clean_multiline_text(value: Any) -> str:
    return re.sub(r"\n{3,}", "\n\n", str(value or "").replace("\r\n", "\n").replace("\r", "\n")).strip()


def _normalize_date_text(value: Any) -> str:
    cleaned = _clean_text(value)
    if not cleaned:
        return ""
    cleaned = re.sub(r"\s*(?:-|~|～|至|到|—|–|－)\s*", " - ", cleaned)
    return _clean_text(cleaned)


def _safe_json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _documents_equal(left: ResumeDocument, right: ResumeDocument) -> bool:
    return _safe_json_dumps(left) == _safe_json_dumps(right)


def _is_plain_record(value: Any) -> bool:
    return isinstance(value, dict)


def _normalize_string_list(values: Any, *, limit: int = 16) -> List[str]:
    if isinstance(values, str):
        raw_items = re.split(r"[\n,，;；/、]+", values)
    elif isinstance(values, list):
        raw_items = values
    else:
        raw_items = []

    normalized: List[str] = []
    seen: set[str] = set()
    for item in raw_items:
        cleaned = _clean_text(item)
        if not cleaned:
            continue
        lowered = cleaned.casefold()
        if lowered in seen:
            continue
        seen.add(lowered)
        normalized.append(cleaned)
        if len(normalized) >= limit:
            break
    return normalized


def _normalize_entity_name(value: Any) -> str:
    cleaned = _clean_text(value)
    if not cleaned:
        return ""
    for pattern in ENTITY_PREFIX_PATTERNS:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return _clean_text(cleaned.strip("“”\"'：: "))


def _normalize_education_field_value(field: Literal["school", "major", "degree", "date"], value: Any) -> str:
    if field in {"school", "major"}:
        cleaned = _normalize_entity_name(value)
    elif field == "date":
        cleaned = _normalize_date_text(value)
    else:
        cleaned = _clean_text(value)

    if not cleaned:
        return ""

    placeholder_prefix_patterns = {
        "school": r"^(?:学校名称|学校|院校名称|院校|本科院校|硕士院校|博士院校)\s*[:：]?\s*",
        "major": r"^(?:专业名称|专业)\s*[:：]?\s*",
        "degree": r"^(?:学历名称|学历|学位名称|学位)\s*[:：]?\s*",
        "date": r"^(?:就读时间|教育时间|时间范围|时间|日期)\s*[:：]?\s*",
    }
    cleaned = _clean_text(re.sub(placeholder_prefix_patterns[field], "", cleaned, flags=re.IGNORECASE))

    placeholder_exact_values = {
        "school": {"学校名称", "学校", "院校名称", "院校", "本科院校", "硕士院校", "博士院校"},
        "major": {"专业名称", "专业"},
        "degree": {"学历名称", "学历", "学位名称", "学位"},
        "date": {"就读时间", "教育时间", "时间范围", "时间", "日期"},
    }
    normalized_placeholder_values = {
        "school": {
            "\u5b66\u6821\u540d\u79f0",
            "\u5b66\u6821",
            "\u9662\u6821\u540d\u79f0",
            "\u9662\u6821",
            "\u672c\u79d1\u9662\u6821",
            "\u7855\u58eb\u9662\u6821",
            "\u535a\u58eb\u9662\u6821",
        },
        "major": {
            "\u4e13\u4e1a\u540d\u79f0",
            "\u4e13\u4e1a",
        },
        "degree": {
            "\u5b66\u5386\u540d\u79f0",
            "\u5b66\u5386",
            "\u5b66\u4f4d\u540d\u79f0",
            "\u5b66\u4f4d",
        },
        "date": {
            "\u5c31\u8bfb\u65f6\u95f4",
            "\u6559\u80b2\u65f6\u95f4",
            "\u65f6\u95f4\u8303\u56f4",
            "\u65f6\u95f4",
            "\u65e5\u671f",
        },
    }
    if cleaned in placeholder_exact_values[field] or cleaned in normalized_placeholder_values[field]:
        return ""
    if field == "school" and (
        re.fullmatch(r"(?:19|20)\d{2}(?:[./-]\d{1,2})?", cleaned)
        or cleaned in {"\u672c\u79d1", "\u7855\u58eb", "\u535a\u58eb", "\u4e13\u4e1a\u540d\u79f0"}
        or re.fullmatch(
            r"(?:\u4fee\u6539|\u6539\u6210|\u6539\u4e3a|\u6362\u6210|\u66ff\u6362|\u66ff\u6362\u6210|\u66ff\u6362\u4e3a|\u66f4\u65b0)(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)",
            cleaned,
            flags=re.IGNORECASE,
        )
    ):
        return ""
    if field == "major" and cleaned in {"\u4e13\u4e1a\u540d\u79f0", "\u5b66\u6821\u540d\u79f0"}:
        return ""
    return cleaned


def _normalize_job_target(value: Any) -> str:
    cleaned = _normalize_entity_name(value)
    if not cleaned:
        return ""
    cleaned = re.sub(
        r"^(?:就是|是|想做|想投|想找|想应聘|目标岗位(?:是)?|目标职位(?:是)?|求职方向(?:是)?|岗位方向(?:是)?|方向(?:是)?)+",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return _clean_text(cleaned)


def _is_range_like(text: str) -> bool:
    cleaned = _clean_text(text)
    return any(separator in cleaned for separator in DATE_RANGE_SEPARATORS)


def _compose_date_text(item: Dict[str, Any]) -> str:
    direct = _normalize_date_text(
        item.get("date")
        or item.get("time")
        or item.get("dateRange")
        or item.get("date_range")
        or item.get("rawDate")
        or item.get("raw_date")
    )
    start = _normalize_date_text(
        item.get("start")
        or item.get("startDate")
        or item.get("start_date")
        or item.get("from")
    )
    end = _normalize_date_text(
        item.get("end")
        or item.get("endDate")
        or item.get("end_date")
        or item.get("to")
    )

    if direct and _is_range_like(direct):
        return direct
    if start and end:
        return f"{start} - {end}"
    if direct:
        return direct
    return start or end


def _looks_like_concrete_experience_line(text: str) -> bool:
    cleaned = _clean_text(text)
    if not cleaned:
        return False
    if re.search(r"\d", cleaned):
        return True
    concrete_tokens = (
        "负责",
        "参与",
        "实现",
        "开发",
        "设计",
        "搭建",
        "优化",
        "测试",
        "部署",
        "维护",
        "排查",
        "上线",
        "落地",
        "编写",
        "重构",
        "对接",
        "完成",
        "支持",
        "推动",
        "构建",
        "使用",
    )
    return any(token in cleaned for token in concrete_tokens)


def _looks_like_summary_pollution(text: str) -> bool:
    cleaned = _clean_text(text)
    if not cleaned:
        return False
    if _looks_like_concrete_experience_line(cleaned):
        return False
    return any(token in cleaned for token in GENERIC_SUMMARY_PHRASES)


def _normalize_description_lines(values: Any, warnings: List[str], *, section_label: str) -> List[str]:
    lines = _normalize_string_list(values, limit=12)
    filtered: List[str] = []
    for line in lines:
        if _looks_like_summary_pollution(line):
            warnings.append(f"{section_label}中的泛化总结已被隔离：{line}")
            continue
        filtered.append(line)
    return filtered


def _normalize_personal_info(value: Any) -> Dict[str, str]:
    source = value if _is_plain_record(value) else {}
    return {
        "name": _normalize_entity_name(source.get("name")),
        "jobTarget": _normalize_job_target(
            source.get("jobTarget")
            or source.get("target_role")
            or source.get("targetRole")
            or source.get("desiredPosition")
        ),
        "phone": _clean_text(source.get("phone")),
        "email": _clean_text(source.get("email")),
        "city": _clean_text(source.get("city") or source.get("location")),
        "summary": _clean_multiline_text(source.get("summary")),
    }


def _normalize_education_item(value: Any) -> Dict[str, Any] | None:
    if not _is_plain_record(value):
        return None
    item = {
        "school": _normalize_education_field_value("school", value.get("school") or value.get("schoolName") or value.get("university")),
        "major": _normalize_education_field_value("major", value.get("major") or value.get("majorName")),
        "degree": _normalize_education_field_value("degree", value.get("degree")),
        "date": _normalize_education_field_value("date", _compose_date_text(value)),
    }
    if not any(item.values()):
        return None
    return item


def _normalize_experience_item(
    value: Any,
    *,
    kind: Literal["internships", "workExperiences", "projects", "campusExperiences"],
    warnings: List[str],
) -> Dict[str, Any] | None:
    if not _is_plain_record(value):
        return None

    if kind == "projects":
        title = _normalize_entity_name(
            value.get("name")
            or value.get("projectName")
            or value.get("title")
            or value.get("organization")
            or value.get("organizationName")
            or value.get("company")
            or value.get("companyName")
        )
        key_name = "name"
        placeholder = "项目"
    elif kind == "campusExperiences":
        title = _normalize_entity_name(
            value.get("organization")
            or value.get("organizationName")
            or value.get("title")
            or value.get("name")
            or value.get("projectName")
            or value.get("company")
            or value.get("companyName")
        )
        key_name = "organization"
        placeholder = "校园经历"
    else:
        title = _normalize_entity_name(
            value.get("company")
            or value.get("companyName")
            or value.get("title")
            or value.get("name")
            or value.get("projectName")
            or value.get("organization")
            or value.get("organizationName")
        )
        key_name = "company"
        placeholder = "经历"

    descriptions = _normalize_description_lines(
        value.get("descriptions")
        or value.get("highlights")
        or value.get("details")
        or value.get("bullets")
        or value.get("achievements"),
        warnings,
        section_label=title or placeholder,
    )

    item = {
        key_name: title,
        "role": _normalize_entity_name(value.get("role") or value.get("position") or value.get("jobTitle")),
        "date": _normalize_date_text(_compose_date_text(value)),
        "descriptions": descriptions,
    }
    if not item[key_name] and not item["role"] and not item["date"] and not item["descriptions"]:
        return None
    return item


def _normalize_honor_title(value: Any) -> str:
    return _normalize_entity_name(value)


def _looks_like_skill_item(value: str) -> bool:
    cleaned = _clean_text(value).lower()
    if not cleaned:
        return False
    if any(marker in cleaned for marker in SKILL_LIKE_MARKERS):
        return True
    return bool(re.fullmatch(r"[a-z0-9+.#/\- ]{2,32}", cleaned))


def _looks_like_honor_item(value: str) -> bool:
    cleaned = _clean_text(value).lower()
    if not cleaned:
        return False
    return any(marker in cleaned for marker in HONOR_LIKE_MARKERS)


def _contains_skill_keyword(value: str) -> bool:
    cleaned = _clean_text(value).lower()
    if not cleaned:
        return False
    return any(marker in cleaned for marker in SKILL_LIKE_MARKERS)


def _looks_like_non_skill_statement(value: str) -> bool:
    cleaned = _clean_multiline_text(value)
    if not cleaned:
        return False
    return NON_SKILL_STATEMENT_PATTERN.search(cleaned) is not None


def _looks_like_skill_content_text(value: str) -> bool:
    cleaned = _clean_skill_display_text(value)
    if not cleaned:
        return False
    if _looks_like_skill_edit_command(cleaned) or _looks_like_honor_statement(cleaned):
        return False
    if _looks_like_non_skill_statement(cleaned) and "\u6280\u80fd" not in cleaned and "skill" not in cleaned.lower():
        return False
    if SKILL_SENTENCE_VERB_PATTERN.search(cleaned):
        return _contains_skill_keyword(cleaned) or any(marker in cleaned for marker in ("\u6280\u80fd", "\u5de5\u5177", "\u80fd\u529b", "\u6280\u672f\u6808"))
    if _looks_like_plain_skill_list(cleaned):
        return all(_contains_skill_keyword(token) or _looks_like_skill_item(token) for token in _split_plain_skill_list(cleaned))
    return _contains_skill_keyword(cleaned) or _looks_like_skill_item(cleaned)


def _normalize_honors(values: Any, skills_sink: List[str]) -> List[str]:
    raw_items: List[str] = []
    if isinstance(values, list):
        for item in values:
            if _is_plain_record(item):
                raw_items.append(_normalize_honor_title(item.get("title") or item.get("name")))
            else:
                raw_items.append(_normalize_honor_title(item))
    elif values is not None:
        raw_items.extend(_normalize_string_list(values))

    honors: List[str] = []
    seen_honors: set[str] = set()
    seen_skills = {item.casefold() for item in skills_sink}
    for item in raw_items:
        cleaned = _clean_text(item)
        if not cleaned:
            continue
        lowered = cleaned.casefold()
        if _looks_like_skill_item(cleaned) and not _looks_like_honor_item(cleaned):
            if lowered not in seen_skills:
                skills_sink.append(cleaned)
                seen_skills.add(lowered)
            continue
        if lowered in seen_honors:
            continue
        seen_honors.add(lowered)
        honors.append(cleaned)
    return honors


def _normalize_skill_category(value: Any, name: str) -> SkillCategory:
    cleaned = _clean_text(value).lower()
    aliases: Dict[str, SkillCategory] = {
        "language": "language",
        "语言": "language",
        "framework": "framework",
        "框架": "framework",
        "database": "database",
        "数据库": "database",
        "tool": "tool",
        "工具": "tool",
        "security": "security",
        "安全": "security",
        "platform": "platform",
        "平台": "platform",
        "other": "other",
        "其他": "other",
    }
    if cleaned in aliases:
        return aliases[cleaned]

    lowered = name.casefold()
    if any(token in lowered for token in ("python", "java", "javascript", "typescript", "go", "rust", "c++", "c#")):
        return "language"
    if any(token in lowered for token in ("vue", "react", "angular", "spring", "fastapi", "django", "flask")):
        return "framework"
    if any(token in lowered for token in ("mysql", "postgres", "redis", "mongodb", "elasticsearch", "sqlite")):
        return "database"
    if any(token in lowered for token in ("linux", "docker", "kubernetes", "nginx", "jenkins")):
        return "platform"
    if any(token in lowered for token in ("burp", "nmap", "wireshark", "xray", "awvs", "metasploit")):
        return "security"
    return "tool"


def _build_skill_id(name: str, index: int) -> str:
    normalized = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", name.casefold()).strip("-")
    return f"skill:{normalized or index}"


def _first_non_blank_text(*values: Any) -> str:
    for value in values:
        cleaned = _clean_text(value)
        if cleaned:
            return cleaned
    return ""


def _normalize_skill_source(value: Any) -> SkillSource:
    return "user_input" if _clean_text(value) == "user_input" else "ai_extracted"


def _clean_skill_display_text(value: Any) -> str:
    cleaned = _clean_multiline_text(value)
    if not cleaned:
        return ""
    cleaned = re.sub(r"^(?:[-*•]\s*|\d+[.)、]\s*)", "", cleaned)
    cleaned = re.sub(
        r"^(?:(?:skills?|skill|stack|tools?|tech(?:nology)?|abilities?)|(?:\u6280\u80fd(?:\u6a21\u5757)?|\u6280\u672f\u6808|\u5de5\u5177|\u80fd\u529b))(?:\s*[:：]\s*)",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return _clean_text(cleaned.strip(";,；，。 "))


def _strip_skill_internal_lead(text: str) -> str:
    cleaned = _clean_skill_display_text(text)
    cleaned = re.sub(r"^(?:\u6211|\u672c\u4eba)\s*", "", cleaned)
    cleaned = re.sub(
        r"^(?:\u719f\u6089|\u638c\u63e1|\u4e86\u89e3|\u660e\u767d|\u4f1a\u4f7f\u7528|\u4f1a\u7528|\u53ef\u4ee5\u4f7f\u7528|\u53ef\u4ee5\u7528|\u80fd\u7528|\u64c5\u957f|\u5177\u5907|\u80fd\u591f\u4f7f\u7528)\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return _clean_text(cleaned)


def _extract_ascii_skill_phrases(text: str) -> List[str]:
    return _merge_unique_strings([], re.findall(r"[A-Za-z][A-Za-z0-9+.#/\-]*(?:\s+[A-Za-z][A-Za-z0-9+.#/\-]*){0,2}", text))


def _derive_skill_normalized_text(text: str) -> str:
    display_text = _clean_skill_display_text(text)
    if not display_text:
        return ""

    internal_text = _strip_skill_internal_lead(display_text)
    ascii_phrases = _extract_ascii_skill_phrases(internal_text)

    if len(ascii_phrases) >= 2:
        return " / ".join(ascii_phrases[:4])

    if len(ascii_phrases) == 1 and internal_text.casefold().startswith(ascii_phrases[0].casefold()):
        return ascii_phrases[0]

    return internal_text or display_text


def _resolve_skill_display_text(item: SkillItem) -> str:
    return _first_non_blank_text(
        item.get("displayText"),
        item.get("rawText"),
        item.get("polishedDescription"),
        *item.get("rawEvidence", []),
        item.get("polishedLabel"),
        item.get("normalizedText"),
        item.get("name"),
    )


def _looks_like_long_skill_text(text: str) -> bool:
    cleaned = _clean_skill_display_text(text)
    if not cleaned:
        return False
    if re.search(r"(?:\u6da6\u8272|\u4f18\u5316|\u6539\u5199|\u603b\u7ed3|\u538b\u7f29|\u7cbe\u7b80|\u751f\u6210|refine|rewrite|summarize)", cleaned, flags=re.IGNORECASE):
        return False
    if re.search(r"(?:\u719f\u6089|\u638c\u63e1|\u4e86\u89e3|\u660e\u767d|\u4f1a\u4f7f\u7528|\u4f1a\u7528|\u53ef\u4ee5\u4f7f\u7528|\u53ef\u4ee5\u7528|\u80fd\u7528|\u64c5\u957f|\u5177\u5907|\u80fd\u591f\u4f7f\u7528)", cleaned):
        return True
    return len(cleaned) > 18 or re.search(r"[；;，,。！？!?]", cleaned) is not None


def _normalize_skill_item(
    value: Any,
    *,
    index: int,
    inherited_category: SkillCategory | None = None,
) -> SkillItem | None:
    if _is_plain_record(value):
        raw_evidence = _merge_unique_strings(
            _normalize_string_list(value.get("rawEvidence") or value.get("evidence")),
            [
                _clean_text(value.get("rawText")),
                _clean_text(value.get("displayText")),
            ],
        )
        display_text = _clean_skill_display_text(
            value.get("displayText")
            or value.get("rawText")
            or value.get("polishedDescription")
            or value.get("description")
            or (raw_evidence[0] if raw_evidence else "")
            or value.get("name")
            or value.get("label")
            or value.get("value")
        )
        raw_text = _clean_skill_display_text(
            value.get("rawText")
            or value.get("displayText")
            or (raw_evidence[0] if raw_evidence else "")
            or display_text
            or value.get("name")
            or value.get("label")
            or value.get("value")
        )
        normalized_text = _first_non_blank_text(
            value.get("normalizedText"),
            value.get("name"),
            _derive_skill_normalized_text(display_text or raw_text),
        )
        name = _first_non_blank_text(
            value.get("name"),
            value.get("normalizedText"),
            normalized_text,
            display_text,
            raw_text,
        )
        if not name and not display_text and not raw_text:
            return None
        candidate_text = display_text or raw_text or name
        if not (_looks_like_honor_item(candidate_text) and not _looks_like_skill_item(candidate_text)) and not _looks_like_skill_content_text(candidate_text):
            return None
        merged_evidence = _merge_unique_strings(raw_evidence, [raw_text or display_text or name])
        return {
            "id": _clean_text(value.get("id")) or _build_skill_id(display_text or name or raw_text, index),
            "name": name or display_text or raw_text,
            "rawText": raw_text or display_text or name,
            "displayText": display_text or raw_text or name,
            "normalizedText": normalized_text or None,
            "category": inherited_category or _normalize_skill_category(value.get("category"), normalized_text or name or display_text or raw_text),
            "rawEvidence": merged_evidence,
            "polishedLabel": _clean_text(value.get("polishedLabel")) or None,
            "polishedDescription": _clean_multiline_text(value.get("polishedDescription") or value.get("description")) or None,
            "source": _normalize_skill_source(value.get("source")),
            "confidence": float(value.get("confidence")) if isinstance(value.get("confidence"), (int, float)) else None,
        }

    display_text = _clean_skill_display_text(value)
    if not display_text:
        return None
    if not (_looks_like_honor_item(display_text) and not _looks_like_skill_item(display_text)) and not _looks_like_skill_content_text(display_text):
        return None

    normalized_text = _derive_skill_normalized_text(display_text)
    name = normalized_text or display_text
    return {
        "id": _build_skill_id(display_text or name, index),
        "name": name,
        "rawText": display_text,
        "displayText": display_text,
        "normalizedText": normalized_text or None,
        "category": inherited_category or _normalize_skill_category("", normalized_text or name),
        "rawEvidence": [display_text],
        "polishedLabel": None,
        "polishedDescription": None,
        "source": "ai_extracted",
    }


def _skill_merge_key(item: SkillItem) -> str:
    return _first_non_blank_text(item.get("displayText"), item.get("rawText"), item.get("name")).casefold()


def _merge_unique_skill_items(base: Iterable[SkillItem], incoming: Iterable[SkillItem]) -> List[SkillItem]:
    merged: List[SkillItem] = []
    seen: Dict[str, int] = {}

    for item in list(incoming) + list(base):
        normalized = _normalize_skill_item(item, index=len(merged))
        if normalized is None:
            continue

        key = _skill_merge_key(normalized)
        normalized_key = _clean_text(normalized.get("normalizedText")).casefold()
        if key not in seen and normalized_key:
            matched_index = next(
                (
                    index
                    for index, current in enumerate(merged)
                    if _clean_text(current.get("normalizedText")).casefold() == normalized_key
                    and (
                        _looks_like_long_skill_text(_resolve_skill_display_text(current))
                        or _looks_like_long_skill_text(_resolve_skill_display_text(normalized))
                    )
                ),
                -1,
            )
            if matched_index >= 0:
                seen[key] = matched_index
        if key in seen:
            current = merged[seen[key]]
            current_display = _first_non_blank_text(
                current.get("displayText"),
                current.get("rawText"),
                current.get("name"),
            )
            incoming_display = _first_non_blank_text(
                normalized.get("displayText"),
                normalized.get("rawText"),
                normalized.get("name"),
            )
            current_is_preferred = current.get("source") == "user_input" and _looks_like_long_skill_text(current_display)
            incoming_is_preferred = normalized.get("source") == "user_input" and _looks_like_long_skill_text(incoming_display)

            if current_is_preferred:
                display_text = _first_non_blank_text(
                    current.get("displayText"),
                    current.get("rawText"),
                    normalized.get("displayText"),
                    normalized.get("rawText"),
                    current.get("name"),
                    normalized.get("name"),
                )
            elif incoming_is_preferred:
                display_text = _first_non_blank_text(
                    normalized.get("displayText"),
                    normalized.get("rawText"),
                    current.get("displayText"),
                    current.get("rawText"),
                    normalized.get("name"),
                    current.get("name"),
                )
            else:
                display_text = current_display if len(current_display) >= len(incoming_display) else incoming_display

            raw_text = _first_non_blank_text(
                current.get("rawText") if current_is_preferred else normalized.get("rawText") if incoming_is_preferred else "",
                current.get("rawText"),
                current.get("displayText"),
                normalized.get("rawText"),
                normalized.get("displayText"),
                display_text,
            )
            normalized_text = _first_non_blank_text(
                current.get("normalizedText"),
                current.get("name"),
                normalized.get("normalizedText"),
                normalized.get("name"),
                _derive_skill_normalized_text(display_text),
            )
            current["displayText"] = display_text or current.get("displayText", "")
            current["rawText"] = raw_text or current.get("rawText", "")
            current["normalizedText"] = normalized_text or current.get("normalizedText")
            current["name"] = _first_non_blank_text(
                normalized.get("name"),
                current.get("name"),
                normalized_text,
                display_text,
            )
            current["category"] = normalized.get("category") or current.get("category") or _normalize_skill_category("", current["name"])
            current["rawEvidence"] = _prune_skill_raw_evidence(
                current,
                [*current.get("rawEvidence", []), *normalized.get("rawEvidence", [])],
            )
            current["polishedLabel"] = normalized.get("polishedLabel") or current.get("polishedLabel")
            current["polishedDescription"] = normalized.get("polishedDescription") or current.get("polishedDescription")
            current["source"] = (
                "user_input"
                if normalized.get("source") == "user_input" or current.get("source") == "user_input"
                else normalized.get("source") or current.get("source") or "ai_extracted"
            )
            current["confidence"] = normalized.get("confidence") or current.get("confidence")
            continue

        seen[key] = len(merged)
        merged.append(normalized)

    return _collapse_redundant_atomic_skill_items(merged)


def _skill_name_appears_in_sentence(name: str, sentence: str) -> bool:
    cleaned_name = _clean_text(name)
    cleaned_sentence = _clean_multiline_text(sentence)
    if not cleaned_name or not cleaned_sentence:
        return False
    if re.fullmatch(r"[A-Za-z0-9+.#/\- ]+", cleaned_name):
        pattern = rf"(?<![A-Za-z0-9]){re.escape(cleaned_name)}(?![A-Za-z0-9])"
        return re.search(pattern, cleaned_sentence, flags=re.IGNORECASE) is not None
    return cleaned_name.casefold() in cleaned_sentence.casefold()


def _expand_skill_match_tokens(values: Iterable[str]) -> List[str]:
    expanded: List[str] = []
    for value in values:
        cleaned = _clean_text(value)
        if not cleaned:
            continue
        expanded.append(cleaned)
        expanded.extend(
            _clean_text(part)
            for part in re.split(r"\s*(?:/|／|\||,|\u3001|\uff0c)\s*", cleaned)
            if _clean_text(part)
        )
    return _merge_unique_strings([], expanded)


def _expand_skill_match_tokens(values: Iterable[str]) -> List[str]:
    expanded: List[str] = []
    for value in values:
        cleaned = _clean_text(value)
        if not cleaned:
            continue
        expanded.append(cleaned)
        expanded.extend(
            _clean_text(part)
            for part in re.split(r"\s*(?:/|\uFF0F|\||,|\u3001|\uff0c)\s*", cleaned)
            if _clean_text(part)
        )
    return _merge_unique_strings([], expanded)


def _prune_skill_raw_evidence(item: SkillItem, values: Iterable[str]) -> List[str]:
    merged = _merge_unique_strings([], values)
    display_text = _clean_skill_display_text(_resolve_skill_display_text(item))
    raw_text = _clean_skill_display_text(item.get("rawText"))
    normalized_text = _clean_skill_display_text(item.get("normalizedText"))
    name_text = _clean_skill_display_text(item.get("name"))

    if _looks_like_long_skill_text(display_text):
        merged = [
            evidence
            for evidence in merged
            if _clean_skill_display_text(evidence).casefold() in {display_text.casefold(), raw_text.casefold()}
            or _clean_skill_display_text(evidence).casefold() not in {normalized_text.casefold(), name_text.casefold()}
        ]

    cleaned = _merge_unique_strings([], merged)
    return cleaned or [raw_text or display_text]


def _collapse_redundant_atomic_skill_items(items: List[SkillItem]) -> List[SkillItem]:
    descriptive_sentences = [
        _resolve_skill_display_text(item)
        for item in items
        if _looks_like_long_skill_text(_resolve_skill_display_text(item))
    ]

    if not descriptive_sentences:
        return items

    collapsed: List[SkillItem] = []
    for item in items:
        display_text = _resolve_skill_display_text(item)
        if _looks_like_long_skill_text(display_text):
            collapsed.append(item)
            continue

        candidate_tokens = _expand_skill_match_tokens(
            [
                item.get("normalizedText"),
                item.get("name"),
                item.get("displayText"),
                item.get("rawText"),
            ]
        )
        if any(
            token.casefold() != sentence.casefold() and _skill_name_appears_in_sentence(token, sentence)
            for token in candidate_tokens
            for sentence in descriptive_sentences
        ):
            continue
        collapsed.append(item)

    return collapsed


def _promote_skill_names_to_items(existing: List[SkillItem], names: List[str]) -> List[SkillItem]:
    additions: List[SkillItem] = []
    seen = {_skill_merge_key(item) for item in existing if _skill_merge_key(item)}
    next_index = len(existing)
    for name in names:
        cleaned = _clean_skill_display_text(name)
        if not cleaned:
            continue
        normalized = _normalize_skill_item(
            {
                "name": _derive_skill_normalized_text(cleaned) or cleaned,
                "rawText": cleaned,
                "displayText": cleaned,
                "normalizedText": _derive_skill_normalized_text(cleaned),
                "rawEvidence": [cleaned],
                "source": "ai_extracted",
            },
            index=next_index,
        )
        next_index += 1
        if normalized is None:
            continue
        key = _skill_merge_key(normalized)
        if key in seen:
            continue
        additions.append(normalized)
        seen.add(key)
    return _merge_unique_skill_items(existing, additions) if additions else existing


def _normalize_skills(values: Any, honors_sink: List[str]) -> List[SkillItem]:
    raw_items: List[Any] = list(values) if isinstance(values, list) else [values] if values is not None else []
    skills: List[SkillItem] = []
    seen_honors = {item.casefold() for item in honors_sink}
    next_index = 0

    while raw_items:
        item = raw_items.pop(0)
        inherited_category: SkillCategory | None = None
        if _is_plain_record(item) and isinstance(item.get("items"), list):
            inherited_category = _normalize_skill_category(item.get("category"), "")
            inherited_source = _clean_text(item.get("source"))
            raw_items = [
                *[
                    {
                        **nested,
                        "category": nested.get("category") or inherited_category,
                        "source": nested.get("source") or inherited_source,
                    }
                    if _is_plain_record(nested)
                    else nested
                    for nested in item.get("items", [])
                ],
                *raw_items,
            ]
            continue

        if isinstance(item, str):
            direct_honor_items = _extract_direct_honor_items_from_text(item)
            if direct_honor_items:
                for honor_item in direct_honor_items:
                    lowered = honor_item.casefold()
                    if lowered not in seen_honors:
                        honors_sink.append(honor_item)
                        seen_honors.add(lowered)
                continue

            parsed_items = _parse_skill_items_from_text(item, source="user_input")
            if parsed_items:
                raw_items = [*parsed_items, *raw_items]
                continue

        normalized = _normalize_skill_item(item, index=next_index, inherited_category=inherited_category)
        next_index += 1
        if normalized is None:
            continue

        direct_honor_items = _extract_direct_honor_items_from_text(
            _first_non_blank_text(normalized.get("displayText"), normalized.get("rawText"), normalized.get("name"))
        )
        if direct_honor_items:
            for honor_item in direct_honor_items:
                lowered = honor_item.casefold()
                if lowered not in seen_honors:
                    honors_sink.append(honor_item)
                    seen_honors.add(lowered)
            continue

        honor_candidate = _first_non_blank_text(normalized.get("normalizedText"), normalized.get("name"), normalized.get("displayText"))
        lowered = honor_candidate.casefold()
        if _looks_like_honor_item(honor_candidate) and not _looks_like_skill_item(honor_candidate):
            if lowered not in seen_honors:
                honors_sink.append(honor_candidate)
                seen_honors.add(lowered)
            continue
        skills.append(normalized)

    return _merge_unique_skill_items([], skills)


def create_empty_resume_document() -> ResumeDocument:
    return {
        "personalInfo": {
            "name": "",
            "jobTarget": "",
            "phone": "",
            "email": "",
            "city": "",
            "summary": "",
        },
        "education": [],
        "internships": [],
        "workExperiences": [],
        "projects": [],
        "campusExperiences": [],
        "honors": [],
        "skills": [],
    }


def normalize_resume_document(value: Any) -> ResumeDocument:
    if not _is_plain_record(value):
        return create_empty_resume_document()

    personal_info = _normalize_personal_info(value.get("personalInfo") or value.get("personal_info") or value)
    warnings: List[str] = []
    normalized_experiences: List[Dict[str, Any]] = []

    if isinstance(value.get("experiences"), list):
        for item in value.get("experiences", []):
            if not _is_plain_record(item):
                continue
            category = _clean_text(item.get("category")).lower()
            kind: Literal["internships", "workExperiences", "projects", "campusExperiences"] | None = None
            if category in {"internship", "intern", "实习"}:
                kind = "internships"
            elif category in {"work", "job", "experience", "工作"}:
                kind = "workExperiences"
            elif category in {"project", "项目"}:
                kind = "projects"
            elif category in {"campus", "校园"}:
                kind = "campusExperiences"
            if kind is None:
                continue
            normalized = _normalize_experience_item(
                {
                    "company": item.get("title"),
                    "name": item.get("title"),
                    "organization": item.get("title"),
                    "role": item.get("role"),
                    "date": item.get("time"),
                    "descriptions": item.get("highlights") or item.get("details"),
                },
                kind=kind,
                warnings=warnings,
            )
            if normalized is not None:
                normalized_experiences.append({"kind": kind, "item": normalized})

    honors_seed: List[str] = []
    skills = _normalize_skills(value.get("skills"), honors_seed)
    skill_names = [item["name"] for item in skills]
    honors = _normalize_honors(value.get("honors") or value.get("awards"), skill_names)
    honors = _normalize_honors(honors_seed + honors, skill_names)
    locked_user_skill_names = {
        _clean_skill_display_text(item["name"])
        for item in skills
        if item.get("source") == "user_input"
        and _clean_skill_display_text(_resolve_skill_display_text(item)) != _clean_skill_display_text(item.get("name"))
    }
    promotable_skill_names = [
        name
        for name in skill_names
        if _clean_skill_display_text(name) not in locked_user_skill_names
    ]
    skills = _promote_skill_names_to_items(skills, promotable_skill_names)

    return {
        "personalInfo": personal_info,
        "education": [
            item
            for item in (
                _normalize_education_item(entry)
                for entry in (value.get("education") if isinstance(value.get("education"), list) else [])
            )
            if item is not None
        ],
        "internships": [
            item
            for item in (
                _normalize_experience_item(entry, kind="internships", warnings=warnings)
                for entry in (value.get("internships") if isinstance(value.get("internships"), list) else [])
            )
            if item is not None
        ] or [entry["item"] for entry in normalized_experiences if entry["kind"] == "internships"],
        "workExperiences": [
            item
            for item in (
                _normalize_experience_item(entry, kind="workExperiences", warnings=warnings)
                for entry in (
                    value.get("workExperiences")
                    if isinstance(value.get("workExperiences"), list)
                    else value.get("work_experiences")
                    if isinstance(value.get("work_experiences"), list)
                    else []
                )
            )
            if item is not None
        ] or [entry["item"] for entry in normalized_experiences if entry["kind"] == "workExperiences"],
        "projects": [
            item
            for item in (
                _normalize_experience_item(entry, kind="projects", warnings=warnings)
                for entry in (
                    value.get("projects")
                    if isinstance(value.get("projects"), list)
                    else value.get("project_experiences")
                    if isinstance(value.get("project_experiences"), list)
                    else []
                )
            )
            if item is not None
        ] or [entry["item"] for entry in normalized_experiences if entry["kind"] == "projects"],
        "campusExperiences": [
            item
            for item in (
                _normalize_experience_item(entry, kind="campusExperiences", warnings=warnings)
                for entry in (value.get("campusExperiences") if isinstance(value.get("campusExperiences"), list) else [])
            )
            if item is not None
        ] or [entry["item"] for entry in normalized_experiences if entry["kind"] == "campusExperiences"],
        "honors": honors,
        "skills": skills,
    }


def _match_education(left: Dict[str, Any], right: Dict[str, Any]) -> bool:
    left_school = _normalize_education_field_value("school", left.get("school"))
    right_school = _normalize_education_field_value("school", right.get("school"))
    left_major = _normalize_education_field_value("major", left.get("major"))
    right_major = _normalize_education_field_value("major", right.get("major"))
    left_date = _normalize_education_field_value("date", left.get("date"))
    right_date = _normalize_education_field_value("date", right.get("date"))
    if left_school and left_school == right_school:
        if left_date and right_date:
            return left_date == right_date
        return True
    if left_major and left_major == right_major and left_date and right_date:
        if left_school and right_school and left_school != right_school:
            return False
        return left_date == right_date
    return False


def _education_field_count(item: Dict[str, Any]) -> int:
    return sum(
        bool(_normalize_education_field_value(field, item.get(field)))
        for field in ("school", "major", "degree", "date")
    )


def _looks_like_noisy_education_major(value: Any) -> bool:
    cleaned = _normalize_education_field_value("major", value)
    if not cleaned:
        return False
    return re.search(r"(?:\u5c31\u8bfb\u4e8e|\u6bd5\u4e1a\u4e8e|\u6211\u7684\u4e13\u4e1a|\u4e13\u4e1a\u662f|\u4e13\u4e1a\u4e3a|\u4e3b\u4fee)", cleaned, flags=re.IGNORECASE) is not None


def _merge_education_pair(preferred: Dict[str, Any], fallback: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "school": _normalize_education_field_value("school", preferred.get("school"))
        or _normalize_education_field_value("school", fallback.get("school")),
        "major": _normalize_education_field_value("major", preferred.get("major"))
        or _normalize_education_field_value("major", fallback.get("major")),
        "degree": _normalize_education_field_value("degree", preferred.get("degree"))
        or _normalize_education_field_value("degree", fallback.get("degree")),
        "date": _normalize_education_field_value("date", preferred.get("date"))
        or _normalize_education_field_value("date", fallback.get("date")),
    }


def _can_collapse_education_items(left: Dict[str, Any], right: Dict[str, Any]) -> bool:
    overlaps = 0
    for field in ("school", "major", "degree", "date"):
        left_value = _normalize_education_field_value(field, left.get(field))
        right_value = _normalize_education_field_value(field, right.get(field))
        if left_value and right_value:
            if left_value != right_value:
                return False
            overlaps += 1
    return overlaps > 0


def _find_education_merge_index(merged: List[Dict[str, Any]], item: Dict[str, Any]) -> int:
    direct_index = next((idx for idx, existing in enumerate(merged) if _match_education(existing, item)), -1)
    if direct_index >= 0:
        return direct_index

    item_school = _normalize_education_field_value("school", item.get("school"))
    item_major = _normalize_education_field_value("major", item.get("major"))
    item_degree = _normalize_education_field_value("degree", item.get("degree"))
    item_date = _normalize_education_field_value("date", item.get("date"))
    if item_school:
        school_replacement_matches = [
            idx
            for idx, existing in enumerate(merged)
            if _normalize_education_field_value("school", existing.get("school"))
            and _normalize_education_field_value("school", existing.get("school")) != item_school
            and any((item_major, item_degree, item_date))
            and (not item_major or _normalize_education_field_value("major", existing.get("major")) == item_major)
            and (not item_degree or _normalize_education_field_value("degree", existing.get("degree")) == item_degree)
            and (not item_date or _normalize_education_field_value("date", existing.get("date")) == item_date)
        ]
        if len(school_replacement_matches) == 1:
            return school_replacement_matches[0]
        return -1
    if len(merged) == 1:
        return 0
    richest_index = max(
        range(len(merged)),
        key=lambda idx: _education_field_count(merged[idx]),
        default=-1,
    )
    if richest_index >= 0 and _education_field_count(merged[richest_index]) >= 2:
        richest_school = _normalize_education_field_value("school", merged[richest_index].get("school"))
        if richest_school:
            return richest_index
    if item_date:
        date_matches = [
            idx for idx, existing in enumerate(merged)
            if _normalize_education_field_value("date", existing.get("date")) == item_date
        ]
        if len(date_matches) == 1:
            return date_matches[0]
    if item_major:
        missing_major_matches = [
            idx for idx, existing in enumerate(merged)
            if not _normalize_education_field_value("major", existing.get("major"))
        ]
        if len(missing_major_matches) == 1:
            return missing_major_matches[0]
    return -1


def _collapse_education_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    collapsed: List[Dict[str, Any]] = []
    for raw_item in items:
        normalized_item = _normalize_education_item(raw_item)
        if normalized_item is None:
            continue
        index = next((idx for idx, existing in enumerate(collapsed) if _can_collapse_education_items(existing, normalized_item)), -1)
        if index < 0:
            collapsed.append(normalized_item)
            continue
        existing = collapsed[index]
        if _education_field_count(normalized_item) > _education_field_count(existing):
            collapsed[index] = _merge_education_pair(normalized_item, existing)
        else:
            collapsed[index] = _merge_education_pair(existing, normalized_item)
    return collapsed


def _match_experience(kind: str, left: Dict[str, Any], right: Dict[str, Any]) -> bool:
    label_key = {
        "internships": "company",
        "workExperiences": "company",
        "projects": "name",
        "campusExperiences": "organization",
    }[kind]
    left_label = _clean_text(left.get(label_key))
    right_label = _clean_text(right.get(label_key))
    if left_label and right_label and left_label == right_label:
        left_date = _clean_text(left.get("date"))
        right_date = _clean_text(right.get("date"))
        return left_date == right_date or not left_date or not right_date
    return False


def _upsert_education_items(base: List[Dict[str, Any]], incoming: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    merged = [item for item in (_normalize_education_item(entry) for entry in deepcopy(base)) if item is not None]
    for item in incoming:
        normalized_item = _normalize_education_item(item)
        if normalized_item is None:
            continue
        index = _find_education_merge_index(merged, normalized_item)
        if index >= 0:
            existing = merged[index]
            incoming_school = _normalize_education_field_value("school", normalized_item.get("school"))
            existing_school = _normalize_education_field_value("school", existing.get("school"))
            incoming_major = _normalize_education_field_value("major", normalized_item.get("major"))
            existing_major = _normalize_education_field_value("major", existing.get("major"))
            prefer_incoming = _education_field_count(normalized_item) > _education_field_count(existing) or (
                incoming_school and existing_school and incoming_school != existing_school
            )
            if incoming_major and _looks_like_noisy_education_major(existing_major) and not _looks_like_noisy_education_major(incoming_major):
                prefer_incoming = True
            if prefer_incoming:
                merged[index] = _merge_education_pair(normalized_item, existing)
            else:
                merged[index] = _merge_education_pair(existing, normalized_item)
        else:
            merged.insert(0, normalized_item)
    return _collapse_education_items(merged)


def _upsert_experience_items(
    base: List[Dict[str, Any]],
    incoming: List[Dict[str, Any]],
    *,
    kind: Literal["internships", "workExperiences", "projects", "campusExperiences"],
) -> List[Dict[str, Any]]:
    merged = deepcopy(base)
    for item in incoming:
        index = next((idx for idx, existing in enumerate(merged) if _match_experience(kind, existing, item)), -1)
        if index >= 0:
            merged[index] = item
        else:
            merged.insert(0, item)
    return merged


def _merge_unique_strings(base: Iterable[str], incoming: Iterable[str]) -> List[str]:
    merged: List[str] = []
    seen: set[str] = set()
    for item in list(incoming) + list(base):
        cleaned = _clean_text(item)
        if not cleaned:
            continue
        lowered = cleaned.casefold()
        if lowered in seen:
            continue
        seen.add(lowered)
        merged.append(cleaned)
    return merged


def build_candidate_resume(
    confirmed_resume: ResumeDocument,
    current_candidate_resume: ResumeDocument,
    extracted_update: Dict[str, Any],
) -> ResumeDocument:
    next_candidate = normalize_resume_document(current_candidate_resume or confirmed_resume)
    personal_info_update = _normalize_personal_info(extracted_update.get("personalInfo"))
    if any(personal_info_update.values()):
        next_candidate["personalInfo"] = {
            **next_candidate["personalInfo"],
            **{key: value for key, value in personal_info_update.items() if value},
        }

    if extracted_update.get("education"):
        next_candidate["education"] = _upsert_education_items(next_candidate["education"], extracted_update["education"])
    for section in ("internships", "workExperiences", "projects", "campusExperiences"):
        if extracted_update.get(section):
            next_candidate[section] = _upsert_experience_items(
                next_candidate[section],
                extracted_update[section],
                kind=section,
            )

    if extracted_update.get("honors"):
        next_candidate["honors"] = _merge_unique_strings(next_candidate["honors"], extracted_update["honors"])
    if extracted_update.get("skills"):
        next_candidate["skills"] = _merge_unique_skill_items(next_candidate["skills"], extracted_update["skills"])
    return normalize_resume_document(next_candidate)


def build_section_replace_patch(confirmed_resume: ResumeDocument, candidate_resume: ResumeDocument) -> Dict[str, Any]:
    operations: List[Dict[str, Any]] = []
    for section in SECTION_KEYS:
        if not _documents_equal({section: confirmed_resume[section]}, {section: candidate_resume[section]}):
            operations.append(
                {
                    "op": "replace",
                    "section": section,
                    "value": deepcopy(candidate_resume[section]),
                }
            )
    return {"operations": operations}


def _resume_has_meaningful_content(resume: ResumeDocument) -> bool:
    if any(_clean_text(value) for value in resume.get("personalInfo", {}).values()):
        return True
    return any(bool(resume.get(section)) for section in SECTION_KEYS if section != "personalInfo")


def _compact_history(history: List[Dict[str, str]] | None) -> List[Dict[str, str]]:
    if not isinstance(history, list):
        return []
    compacted: List[Dict[str, str]] = []
    for item in history[-4:]:
        if not isinstance(item, dict):
            continue
        role = _clean_text(item.get("role"))
        content = _clean_text(item.get("content"))
        if role not in {"user", "assistant"} or not content:
            continue
        compacted.append({"role": role, "content": content[:500]})
    return compacted


def _looks_like_education_edit_command(user_text: str) -> bool:
    text = _clean_multiline_text(user_text)
    if not text:
        return False
    return re.search(
        r"(?:\u4fee\u6539|\u6539\u6210|\u6539\u4e3a|\u6539|\u6362\u6210|\u66ff\u6362\u6210|\u66ff\u6362|\u66f4\u65b0).*(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821|\u4e13\u4e1a|\u5b66\u5386|\u5b66\u4f4d|\u65f6\u95f4|\u5c31\u8bfb\u65f6\u95f4|\u6bd5\u4e1a\u65f6\u95f4)",
        text,
        flags=re.IGNORECASE,
    ) is not None


def _select_education_context_index(
    existing_education: List[Dict[str, Any]],
    incoming_item: Dict[str, Any],
    history: List[Dict[str, str]] | None = None,
    user_text: str = "",
) -> int:
    if not existing_education:
        return -1

    normalized_existing = [
        item
        for item in (_normalize_education_item(entry) for entry in existing_education)
        if item is not None
    ]
    if not normalized_existing:
        return -1

    incoming_school = _normalize_education_field_value("school", incoming_item.get("school"))
    if incoming_school and not _looks_like_education_edit_command(user_text):
        return -1

    incoming_fields = {
        field
        for field in ("major", "degree", "date")
        if _normalize_education_field_value(field, incoming_item.get(field))
    }

    normalized_history = history if isinstance(history, list) else []
    for message in reversed(normalized_history):
        content = _clean_multiline_text(message.get("content"))
        if not content:
            continue
        matched_indices = [
            index
            for index, item in enumerate(normalized_existing)
            if item.get("school") and item["school"] in content
        ]
        if len(matched_indices) == 1:
            return matched_indices[0]

    if incoming_fields:
        missing_matches = [
            index
            for index, item in enumerate(normalized_existing)
            if item.get("school")
            and any(not _normalize_education_field_value(field, item.get(field)) for field in incoming_fields)
        ]
        if len(missing_matches) == 1:
            return missing_matches[0]

    incomplete_matches = [
        index
        for index, item in enumerate(normalized_existing)
        if item.get("school")
        and any(not _normalize_education_field_value(field, item.get(field)) for field in ("major", "degree", "date"))
    ]
    if len(incomplete_matches) == 1:
        return incomplete_matches[0]
    if incomplete_matches:
        return incomplete_matches[0]

    if len(normalized_existing) == 1:
        return 0

    return -1


def _extract_json_object(raw_text: str) -> Dict[str, Any]:
    cleaned = str(raw_text or "").strip()
    if not cleaned:
        raise ValueError("resume extractor returned empty text")
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char != "{":
            continue
        try:
            parsed, _ = decoder.raw_decode(cleaned[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    raise ValueError("resume extractor did not return a valid JSON object")


def _extract_chat_text(response: Any) -> str:
    choices = getattr(response, "choices", None) or []
    if not choices:
        raise ValueError("resume extractor returned empty choices")
    message = getattr(choices[0], "message", None)
    if message is None:
        raise ValueError("resume extractor response is missing message")
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: List[str] = []
        for item in content:
            text = getattr(item, "text", None)
            if text:
                parts.append(str(text))
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        return "\n".join(parts).strip()
    return str(content or "").strip()


def _extract_partial_json_object(raw_text: str) -> Dict[str, Any]:
    cleaned = str(raw_text or "").strip()
    if not cleaned:
        return {}

    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start_index = cleaned.find("{")
    if start_index < 0:
        return {}
    cleaned = cleaned[start_index:]

    decoder = json.JSONDecoder()
    cursor = 1
    result: Dict[str, Any] = {}

    while cursor < len(cleaned):
        while cursor < len(cleaned) and cleaned[cursor] in " \r\n\t,":
            cursor += 1
        if cursor >= len(cleaned) or cleaned[cursor] == "}":
            break
        if cleaned[cursor] != '"':
            break

        try:
            key, key_offset = decoder.raw_decode(cleaned[cursor:])
        except json.JSONDecodeError:
            break
        if not isinstance(key, str):
            break
        cursor += key_offset

        while cursor < len(cleaned) and cleaned[cursor] in " \r\n\t":
            cursor += 1
        if cursor >= len(cleaned) or cleaned[cursor] != ":":
            break
        cursor += 1

        while cursor < len(cleaned) and cleaned[cursor] in " \r\n\t":
            cursor += 1
        if cursor >= len(cleaned):
            break

        try:
            value, value_offset = decoder.raw_decode(cleaned[cursor:])
        except json.JSONDecodeError:
            break

        result[key] = value
        cursor += value_offset

    return result


def _is_json_mode_not_supported_error(exc: Exception) -> bool:
    message = str(exc).lower()
    if "response_format" in message and "json" in message:
        return True
    return any(marker in message for marker in ("json_object", "json_schema", "unsupported", "not support", "invalid param"))


def _build_pending_questions(extracted_update: Dict[str, Any], low_confidence_fields: List[Dict[str, str]]) -> List[str]:
    questions = _normalize_string_list(extracted_update.get("pendingQuestions"), limit=8)

    for item in extracted_update.get("education", []):
        if not isinstance(item, dict):
            continue
        school = _clean_text(item.get("school"))
        major = _clean_text(item.get("major"))
        date = _compose_date_text(item)
        if school and not date:
            questions.append(f"教育经历「{school}」的时间区间还不完整，请补充开始和结束时间。")
        if school and not major:
            questions.append(f"教育经历「{school}」的专业信息还不完整，请补充专业名称。")

    for section_name, label_key, section_label in (
        ("internships", "company", "实习经历"),
        ("workExperiences", "company", "工作经历"),
        ("projects", "name", "项目经历"),
        ("campusExperiences", "organization", "校园经历"),
    ):
        for item in extracted_update.get(section_name, []):
            if not isinstance(item, dict):
                continue
            title = _clean_text(item.get(label_key))
            date = _compose_date_text(item)
            role = _clean_text(item.get("role"))
            if title and not date:
                questions.append(f"{section_label}「{title}」的时间区间还不完整，请补充开始和结束时间。")
            if title and not role:
                questions.append(f"{section_label}「{title}」的角色信息还不完整，请补充岗位或担任角色。")

    for field in low_confidence_fields:
        section = _clean_text(field.get("section"))
        name = _clean_text(field.get("field"))
        value = _clean_text(field.get("value"))
        if not section or not name or not value:
            continue
        questions.append(f"请确认 {section}.{name} 是否应为「{value}」。")

    return _normalize_string_list(questions, limit=8)


def _build_warnings(extracted_update: Dict[str, Any], validation_warnings: List[str]) -> List[str]:
    combined = _normalize_string_list(extracted_update.get("warnings"), limit=8) + validation_warnings
    return _normalize_string_list(combined, limit=8)


def _extract_obvious_personal_info_from_text(user_text: str) -> Dict[str, str]:
    text = _clean_multiline_text(user_text)
    if not text:
        return {}

    extracted: Dict[str, str] = {}

    name_patterns = (
        r"(?:我叫|我是|姓名[是为:]?)\s*([A-Za-z][A-Za-z .'-]{1,40}|[\u4e00-\u9fff·]{2,16})(?=[，。,.！!？?\s]|$)",
        r"名字[叫是为:]?\s*([A-Za-z][A-Za-z .'-]{1,40}|[\u4e00-\u9fff·]{2,16})(?=[，。,.！!？?\s]|$)",
    )
    for pattern in name_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            candidate_name = _normalize_entity_name(match.group(1))
            if candidate_name:
                extracted["name"] = candidate_name
                break

    email_match = re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text)
    if email_match:
        extracted["email"] = _clean_text(email_match.group(0))

    phone_match = re.search(r"(?<!\d)(1[3-9]\d{9})(?!\d)", text)
    if phone_match:
        extracted["phone"] = phone_match.group(1)

    city_patterns = (
        r"(?:现居|居住在|坐标|base在|base)\s*([\u4e00-\u9fff]{2,12})",
        r"(?:在|来自)\s*([\u4e00-\u9fff]{2,12})(?:工作|读书|上学|生活|发展|找工作|求职|)$",
    )
    for pattern in city_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            city = _clean_text(match.group(1))
            if city:
                extracted["city"] = city
                break

    job_target_patterns = (
        r"(?:求职意向|目标岗位|目标职位|应聘|想投|想找|岗位方向是|方向是)\s*[:：]?\s*([A-Za-z0-9+\-/#.\u4e00-\u9fff]{2,32})",
        r"(?:投递|面试)\s*([A-Za-z0-9+\-/#.\u4e00-\u9fff]{2,32})\s*(?:岗位|职位)",
    )
    for pattern in job_target_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            job_target = _normalize_job_target(match.group(1))
            if job_target:
                extracted["jobTarget"] = job_target
                break

    return extracted


def _extract_obvious_personal_info_from_text_ascii(user_text: str) -> Dict[str, str]:
    text = _clean_multiline_text(user_text)
    if not text:
        return {}

    extracted: Dict[str, str] = {}

    name_patterns = (
        "(?:\u6211\u53eb|\u6211\u662f|\u59d3\u540d[\u662f\u4e3a:]?)\\s*([A-Za-z][A-Za-z .'-]{1,40}|[\u4e00-\u9fff\u00b7]{2,16})(?=[\uff0c\u3002,.!\uff01?\uff1f\\s]|$)",
        "\u540d\u5b57[\u53eb\u662f\u4e3a:]?\\s*([A-Za-z][A-Za-z .'-]{1,40}|[\u4e00-\u9fff\u00b7]{2,16})(?=[\uff0c\u3002,.!\uff01?\uff1f\\s]|$)",
    )
    for pattern in name_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            candidate_name = _normalize_entity_name(match.group(1))
            if candidate_name:
                extracted["name"] = candidate_name
                break

    email_match = re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text)
    if email_match:
        extracted["email"] = _clean_text(email_match.group(0))

    phone_match = re.search(r"(?<!\d)(1[3-9]\d{9})(?!\d)", text)
    if phone_match:
        extracted["phone"] = phone_match.group(1)

    city_patterns = (
        "(?:\u73b0\u5c45|\u5c45\u4f4f\u5728|\u5750\u6807|base\u5728|base)\\s*([\u4e00-\u9fff]{2,12})",
        "(?:\u5728|\u6765\u81ea)\\s*([\u4e00-\u9fff]{2,12})(?:\u5de5\u4f5c|\u8bfb\u4e66|\u4e0a\u5b66|\u751f\u6d3b|\u53d1\u5c55|\u627e\u5de5\u4f5c|\u6c42\u804c|)$",
    )
    for pattern in city_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            city = _clean_text(match.group(1))
            if city:
                extracted["city"] = city
                break

    job_target_patterns = (
        "(?:\u6c42\u804c\u610f\u5411|\u76ee\u6807\u5c97\u4f4d|\u76ee\u6807\u804c\u4f4d|\u5e94\u8058|\u60f3\u6295|\u60f3\u627e|\u5c97\u4f4d\u65b9\u5411\u662f|\u65b9\u5411\u662f)\\s*[:\uff1a]?\\s*([A-Za-z0-9+\\-/#.\u4e00-\u9fff]{2,32})",
        "(?:\u6295\u9012|\u9762\u8bd5)\\s*([A-Za-z0-9+\\-/#.\u4e00-\u9fff]{2,32})\\s*(?:\u5c97\u4f4d|\u804c\u4f4d)",
    )
    for pattern in job_target_patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            job_target = _normalize_job_target(match.group(1))
            if job_target:
                extracted["jobTarget"] = job_target
                break

    return extracted


def _split_first_clause(text: str) -> str:
    candidate = _clean_multiline_text(text)
    if not candidate:
        return ""
    for delimiter in ("\n", "\r", "\t", "\u3002", "\uff0c", ",", ".", "!", "\uff01", "?", "\uff1f", ";", "\uff1b"):
        index = candidate.find(delimiter)
        if index >= 0:
            candidate = candidate[:index]
            break
    return _clean_text(candidate)


def _extract_prefixed_clause_value(text: str, prefixes: Iterable[str]) -> str:
    for prefix in prefixes:
        index = text.find(prefix)
        if index < 0:
            continue
        candidate = text[index + len(prefix):].lstrip(" :\uff1a\u662f\u4e3a")
        candidate = _split_first_clause(candidate)
        candidate = _normalize_entity_name(candidate)
        if candidate:
            return candidate
    return ""


def _extract_skill_clause_segments(text: str) -> List[str]:
    segments: List[str] = []
    patterns = (
        r"(?:技能(?:方面|上)?|技术栈(?:方面)?|工具(?:方面)?)[，,:：]?\s*(.+)",
        r"(?:熟悉|掌握|了解|会用|会使用|使用过)\s*(.+)",
    )
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            clause = _split_first_clause(match.group(1))
            clause = re.sub(
                r"(?:等?[\u4e00-\u9fffA-Za-z0-9/、,，+\- ]{0,16})?(?:工具|框架|语言|技术栈)?(?:的使用|使用经验|能力|方面)?$",
                "",
                clause,
                flags=re.IGNORECASE,
            )
            clause = _clean_text(clause)
            if clause:
                segments.append(clause)
    return segments


def _split_skill_segments_by_semicolon(text: str) -> List[str]:
    return [
        _clean_skill_display_text(item)
        for item in re.split(r"\s*[;；]+\s*", _clean_multiline_text(text))
        if _clean_skill_display_text(item)
    ]


def _strip_skill_clause_prefix(text: str) -> str:
    cleaned = _clean_text(text)
    cleaned = re.sub(
        r"^(?:我(?:对)?|关于)?\s*(?:在)?\s*(?:技能(?:方面|上)?|技术栈(?:方面)?|工具(?:方面)?|安全工具)?\s*[:：,，]?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(
        r"^(?:熟悉|掌握|了解|会用|会使用|使用过|使用|具备|能够使用)\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    return _clean_text(cleaned.strip("，,；;。.!！?？"))


def _normalize_skill_clause_label(text: str) -> str:
    cleaned = _strip_skill_clause_prefix(text)
    if not cleaned:
        return ""

    ascii_terms = _merge_unique_strings(
        [],
        re.findall(r"[A-Za-z][A-Za-z0-9+.#/\-]{1,24}", cleaned),
    )
    if len(ascii_terms) >= 2:
        return " / ".join(ascii_terms[:4])
    if len(ascii_terms) == 1:
        return ascii_terms[0]

    first_phrase = re.split(r"[，,：:、/]", cleaned, maxsplit=1)[0]
    first_phrase = _clean_text(first_phrase)
    first_phrase = re.sub(r"的(?=流程|体系|方法|规范|能力|经验)", "", first_phrase)
    return first_phrase[:24]


def _build_skill_item_from_clause(clause: str, index: int) -> SkillItem | None:
    cleaned_clause = _strip_skill_clause_prefix(clause)
    original_clause = _clean_text(clause)
    label = _normalize_skill_clause_label(clause)
    if not label:
        return None
    return _normalize_skill_item(
        {
            "name": label,
            "rawEvidence": [original_clause or cleaned_clause or clause],
            "polishedDescription": original_clause or cleaned_clause or clause,
        },
        index=index,
    )


def _looks_like_descriptive_skill_sentence(text: str) -> bool:
    cleaned = _clean_multiline_text(text)
    if not cleaned:
        return False
    if any(token in cleaned for token in ("帮我", "请", "可以", "能不能", "优化", "润色", "压缩", "精简", "改写", "生成", "整理")):
        return False
    if not any(token in cleaned for token in ("熟悉", "掌握", "了解", "会用", "会使用", "使用")):
        return False
    return len(re.findall(r"[A-Za-z][A-Za-z0-9+.#/\-]{1,24}", cleaned)) >= 2


def _build_skill_item_from_sentence(sentence: str, index: int) -> SkillItem | None:
    cleaned_sentence = _clean_multiline_text(sentence)
    if not cleaned_sentence:
        return None
    label = _normalize_skill_clause_label(cleaned_sentence)
    if not label:
        return None
    return _normalize_skill_item(
        {
            "name": label,
            "rawEvidence": [cleaned_sentence],
            "polishedDescription": cleaned_sentence,
        },
        index=index,
    )


def _extract_obvious_skill_items_from_text(user_text: str) -> List[SkillItem]:
    text = _clean_multiline_text(user_text)
    if not text:
        return []

    generic_skill_words = {"skills", "skill", "tools", "tool", "stack", "tech", "technology"}
    ascii_skill_terms = re.findall(r"[A-Za-z][A-Za-z0-9+.#/\-]{1,24}", text)
    has_skill_context = any(marker in text for marker in ("技能", "技术栈", "工具", "熟悉", "掌握", "会用", "会使用", "了解"))
    if not has_skill_context and len(ascii_skill_terms) < 2:
        return []

    semicolon_segments = _split_skill_segments_by_semicolon(text)
    if len(semicolon_segments) >= 2:
        clause_items = [
            _build_skill_item_from_clause(segment, index)
            for index, segment in enumerate(semicolon_segments)
        ]
        return _merge_unique_skill_items([], [item for item in clause_items if item is not None])

    if _looks_like_descriptive_skill_sentence(text):
        sentence_item = _build_skill_item_from_sentence(text, 0)
        if sentence_item is not None:
            return [sentence_item]

    segments = _extract_skill_clause_segments(text)
    if not segments:
        segments = [text]

    candidates: List[SkillItem] = []
    seen: set[str] = set()
    next_index = 0
    for segment in segments:
        ascii_terms = re.findall(r"[A-Za-z][A-Za-z0-9+.#/\-]{1,24}", segment)
        chinese_terms = re.split(r"[、,，/；;|]", segment)
        raw_terms = [*ascii_terms, *chinese_terms]
        for term in raw_terms:
            cleaned = _clean_text(term)
            cleaned = re.sub(r"^(?:我|对于|包括|比如|例如|像|以及|还有)", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"(?:等|等等)$", "", cleaned)
            cleaned = _clean_text(cleaned)
            if not cleaned or len(cleaned) < 2:
                continue
            if cleaned.casefold() in generic_skill_words:
                continue
            if not _looks_like_skill_item(cleaned):
                continue
            lowered = cleaned.casefold()
            if lowered in seen:
                continue
            seen.add(lowered)
            normalized = _normalize_skill_item(
                {
                    "name": cleaned,
                    "rawEvidence": [segment],
                },
                index=next_index,
            )
            next_index += 1
            if normalized is not None:
                candidates.append(normalized)
    return candidates


def _looks_like_descriptive_skill_sentence(text: str) -> bool:
    cleaned = _clean_skill_display_text(text)
    if not cleaned:
        return False
    if re.search(r"(?:\u6da6\u8272|\u4f18\u5316|\u6539\u5199|\u603b\u7ed3|\u538b\u7f29|\u7cbe\u7b80|\u751f\u6210|refine|rewrite|summarize)", cleaned, flags=re.IGNORECASE):
        return False
    return SKILL_SENTENCE_VERB_PATTERN.search(cleaned) is not None and _looks_like_skill_content_text(cleaned)


def _looks_like_plain_skill_list(text: str) -> bool:
    cleaned = _clean_skill_display_text(text)
    if not cleaned:
        return False
    if re.search(r"(?:\u719f\u6089|\u638c\u63e1|\u4e86\u89e3|\u660e\u767d|\u4f1a\u4f7f\u7528|\u4f1a\u7528|\u53ef\u4ee5\u4f7f\u7528|\u53ef\u4ee5\u7528|\u80fd\u7528|\u64c5\u957f|\u5177\u5907|\u80fd\u591f\u4f7f\u7528)", cleaned):
        return False

    tokens = [
        _clean_skill_display_text(item)
        for item in re.split(r"\s*[\u3001,\uff0c|]+\s*", cleaned)
        if _clean_skill_display_text(item)
    ]
    if len(tokens) < 2:
        return False

    return all(len(token) <= 40 and re.search(r"[。！？!?]", token) is None for token in tokens)


def _split_plain_skill_list(text: str) -> List[str]:
    return _merge_unique_strings(
        [],
        [
            _clean_skill_display_text(item)
            for item in re.split(r"\s*[\u3001,\uff0c|]+\s*", _clean_skill_display_text(text))
            if _clean_skill_display_text(item)
        ],
    )


def _looks_like_skill_segment(text: str) -> bool:
    cleaned = _clean_skill_display_text(text)
    if not cleaned:
        return False
    return _looks_like_skill_content_text(cleaned)


def _build_skill_item_from_clause(clause: str, index: int, source: SkillSource = "user_input") -> SkillItem | None:
    display_text = _clean_skill_display_text(clause)
    if not display_text:
        return None
    normalized_text = _derive_skill_normalized_text(display_text)
    return _normalize_skill_item(
        {
            "name": normalized_text or display_text,
            "rawText": display_text,
            "displayText": display_text,
            "normalizedText": normalized_text or None,
            "rawEvidence": [display_text],
            "source": source,
        },
        index=index,
    )


def _split_skill_input_segments(text: str) -> List[str]:
    segments: List[str] = []

    for raw_line in re.split(r"\n+", _clean_multiline_text(text)):
        line = _clean_skill_display_text(raw_line)
        if not line:
            continue

        semicolon_segments = [
            _clean_skill_display_text(item)
            for item in re.split(r"\s*[;\uFF1B；]+\s*", line)
            if _clean_skill_display_text(item)
        ]
        if len(semicolon_segments) > 1:
            segments.extend(segment for segment in semicolon_segments if _looks_like_skill_segment(segment))
            continue

        if _looks_like_plain_skill_list(line):
            segments.extend(_split_plain_skill_list(line))
            continue

        if _looks_like_skill_segment(line):
            segments.append(line)

    return _merge_unique_strings([], segments)


def _parse_skill_items_from_text(text: str, source: SkillSource = "user_input") -> List[SkillItem]:
    items = [
        item
        for index, segment in enumerate(_split_skill_input_segments(text))
        for item in [_build_skill_item_from_clause(segment, index, source)]
        if item is not None
    ]
    return _merge_unique_skill_items([], items)


def _extract_obvious_skill_items_from_text(user_text: str) -> List[SkillItem]:
    text = _clean_multiline_text(user_text)
    if not text:
        return []
    if _looks_like_skill_edit_command(text) or _looks_like_honor_statement(text):
        return []
    if not _looks_like_skill_content_text(text) and not _looks_like_plain_skill_list(text):
        return []

    has_skill_context = (
        re.search(r"(?:skills?|skill|stack|tools?|tech(?:nology)?)", text, flags=re.IGNORECASE) is not None
        or any(marker in text for marker in ("\u6280\u80fd", "\u6280\u672f\u6808", "\u5de5\u5177", "\u80fd\u529b"))
        or _looks_like_descriptive_skill_sentence(text)
    )

    if not has_skill_context and not _looks_like_plain_skill_list(text):
        return []

    return _parse_skill_items_from_text(text, source="user_input")


def _looks_like_skill_edit_command(user_text: str) -> bool:
    text = _clean_multiline_text(user_text)
    if not text:
        return False
    return re.search(r"(?:\u5220\u9664|\u5220\u6389|\u53bb\u6389|\u79fb\u9664).*(?:\u6280\u80fd|skills?|skill)", text, flags=re.IGNORECASE) is not None


def _looks_like_honor_statement(user_text: str) -> bool:
    text = _clean_multiline_text(user_text)
    if not text:
        return False

    if re.search(r"(?:\u8363\u8a89|\u5956\u9879|\u5956|\u8bc1\u4e66|\u8ba4\u8bc1|\u8d44\u683c\u8bc1|\u8d44\u8d28)", text, flags=re.IGNORECASE):
        return True

    has_honor_verb = re.search(
        r"(?:\u83b7\u5f97\u8fc7|\u83b7\u5f97\u4e86|\u83b7\u5f97|\u62ff\u5230\u8fc7|\u62ff\u5230\u4e86|\u62ff\u8fc7|\u53d6\u5f97\u4e86|\u901a\u8fc7\u4e86|\u901a\u8fc7|\u8003\u8fc7|\u8003\u53d6\u4e86|\u62e5\u6709)",
        text,
        flags=re.IGNORECASE,
    ) is not None
    has_honor_marker = re.search(
        r"(?:CISP(?:-[A-Z]+)?|CISSP|PMP|PAT|CET[-\s]?[46]|\u8f6f\u8003|\u84dd\u6865|\u7ade\u8d5b|\u6bd4\u8d5b|\u8bc1\u4e66|\u8ba4\u8bc1|\u5956\u9879|\u8363\u8a89|\u8d44\u683c\u8bc1|\u8d44\u8d28)",
        text,
        flags=re.IGNORECASE,
    ) is not None
    return has_honor_verb and has_honor_marker


def _extract_direct_honor_items_from_text(user_text: str) -> List[str]:
    text = _clean_multiline_text(user_text)
    if not text or _looks_like_skill_edit_command(text) or not _looks_like_honor_statement(text):
        return []

    items: List[str] = []
    for raw_line in re.split(r"\n+", text):
        line = _clean_text(raw_line)
        if not line:
            continue
        line = re.sub(
            r"^(?:\u6211)?(?:\u83b7\u5f97\u8fc7|\u83b7\u5f97\u4e86|\u83b7\u5f97|\u62ff\u5230\u8fc7|\u62ff\u5230\u4e86|\u62ff\u8fc7|\u53d6\u5f97\u4e86|\u901a\u8fc7\u4e86|\u901a\u8fc7|\u8003\u8fc7|\u8003\u53d6\u4e86|\u62e5\u6709)\s*",
            "",
            line,
            flags=re.IGNORECASE,
        )
        parts = [
            _normalize_honor_title(segment)
            for segment in re.split(r"\s*(?:[;\uFF1B/\u3001,\uFF0C]|\u548c|\u53ca|\u4ee5\u53ca)\s*", line)
        ]
        items.extend(item for item in parts if item)

    return _merge_unique_strings([], items)


def _extract_direct_skill_items_from_text(user_text: str) -> List[SkillItem]:
    text = _clean_multiline_text(user_text)
    if not text:
        return []
    if _looks_like_skill_edit_command(text) or _looks_like_honor_statement(text):
        return []
    if re.search(
        r"(?:\u6da6\u8272|\u4f18\u5316|\u6539\u5199|\u603b\u7ed3|\u538b\u7f29|\u7cbe\u7b80|\u751f\u6210|\u6253\u5f00|\u5220\u9664|\u79fb\u9664|\u4e3a\u4ec0\u4e48|\u600e\u4e48|\u80fd\u4e0d\u80fd|\u5e2e\u6211|\u8bf7)",
        text,
        flags=re.IGNORECASE,
    ):
        return []

    segments = [
        _clean_skill_display_text(segment)
        for raw_line in re.split(r"\n+", text)
        for segment in re.split(r"\s*[;\uFF1B；]+\s*", raw_line)
        if _clean_skill_display_text(segment) and _looks_like_skill_content_text(segment)
    ]

    return _merge_unique_skill_items(
        [],
        [
            {
                "name": _derive_skill_normalized_text(segment) or segment,
                "rawText": segment,
                "displayText": segment,
                "normalizedText": _derive_skill_normalized_text(segment) or None,
                "rawEvidence": [segment],
                "source": "user_input",
            }
            for segment in _merge_unique_strings([], segments)
        ],
    )


def _is_direct_skill_only_turn(user_text: str) -> bool:
    text = _clean_multiline_text(user_text)
    if not text:
        return False

    direct_skill_items = _extract_direct_skill_items_from_text(text)
    if not direct_skill_items:
        return False

    if re.search(
        r"(?:\u6211\u53eb|\u6211\u662f|\u59d3\u540d|\u540d\u5b57|\u7535\u8bdd|\u90ae\u7bb1|\u57ce\u5e02|\u6c42\u804c|\u76ee\u6807\u5c97\u4f4d|\u4e2a\u4eba\u603b\u7ed3|\u5b66\u6821|\u5b66\u5386|\u4e13\u4e1a|\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u5b9e\u4e60|\u5de5\u4f5c|\u9879\u76ee|\u6821\u56ed|\u793e\u56e2|\u5956\u9879|\u8bc1\u4e66|\u8ba4\u8bc1)",
        text,
        flags=re.IGNORECASE,
    ):
        return False

    return True


def _extract_obvious_personal_info_from_text_simple(user_text: str) -> Dict[str, str]:
    text = _clean_multiline_text(user_text)
    if not text:
        return {}

    extracted: Dict[str, str] = {}

    name = _extract_prefixed_clause_value(
        text,
        (
            "\u6211\u53eb",
            "\u6211\u662f",
            "\u59d3\u540d",
            "\u540d\u5b57",
        ),
    )
    if name:
        extracted["name"] = name

    email_match = re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text)
    if email_match:
        extracted["email"] = _clean_text(email_match.group(0))

    phone_match = re.search(r"(?<!\d)(1[3-9]\d{9})(?!\d)", text)
    if phone_match:
        extracted["phone"] = phone_match.group(1)

    job_target = _extract_prefixed_clause_value(
        text,
        (
            "\u6c42\u804c\u610f\u5411",
            "\u76ee\u6807\u5c97\u4f4d",
            "\u76ee\u6807\u804c\u4f4d",
            "\u5e94\u8058",
            "\u60f3\u6295",
            "\u60f3\u627e",
            "\u5c97\u4f4d\u65b9\u5411\u662f",
            "\u65b9\u5411\u662f",
        ),
    )
    job_target = _normalize_job_target(job_target)
    if job_target:
        extracted["jobTarget"] = job_target

    city = _extract_prefixed_clause_value(
        text,
        (
            "\u73b0\u5c45",
            "\u5c45\u4f4f\u5728",
            "\u5750\u6807",
            "base\u5728",
            "base",
            "\u6765\u81ea",
        ),
    )
    if city:
        extracted["city"] = city

    return extracted


def _clean_education_major_candidate(value: Any, school: str = "") -> str:
    cleaned = _normalize_entity_name(value)
    if not cleaned:
        return ""
    if school and cleaned.startswith(school):
        cleaned = cleaned[len(school):]
    elif school:
        cleaned = cleaned.replace(school, "", 1)
    cleaned = _clean_text(cleaned)
    cleaned = re.sub(
        r"^(?:我(?:的)?(?:本科|硕士|博士|研究生)?(?:就读于|毕业于)?|(?:本科|硕士|博士|研究生)(?:就读于|毕业于)?|就读于|毕业于|我的专业是|专业是|专业为|主修|学的是)\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"(?:专业|方向)$", "", cleaned, flags=re.IGNORECASE)
    cleaned = _clean_text(cleaned)
    if re.search(r"(?:大学|学院|学校|就读于|毕业于|时间为|时间是)", cleaned, flags=re.IGNORECASE):
        return ""
    return cleaned


def _extract_obvious_education_item_from_text(user_text: str) -> Dict[str, Any] | None:
    text = _clean_multiline_text(user_text)
    if not text:
        return None

    school = ""
    for pattern in (
        r"(?:\u4fee\u6539|\u6539\u4e3a|\u6539\u6210|\u6362\u6210|\u66ff\u6362\u4e3a|\u66ff\u6362\u6210|\u66ff\u6362|\u66f4\u65b0)(?:\u6211\u7684)?(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)\s*(?:\u4e3a|\u6210)?\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"(?:\u628a)?(?:\u6211\u7684)?(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)\s*(?:\u4fee\u6539\u4e3a|\u6539\u4e3a|\u6539\u6210|\u6362\u6210|\u66ff\u6362\u4e3a|\u66ff\u6362\u6210|\u66f4\u65b0\u4e3a)\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
    ):
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        school = _normalize_entity_name(match.group(1))
        if school:
            break
    if not school and _looks_like_education_edit_command(text):
        school_candidates = [
            _normalize_entity_name(candidate)
            for candidate in re.findall(
                r"([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
                text,
                flags=re.IGNORECASE,
            )
        ]
        school_candidates = [
            candidate
            for candidate in school_candidates
            if candidate
            and candidate not in {"\u5b66\u6821", "\u5927\u5b66", "\u9662\u6821"}
            and not re.search(
                r"(?:\u4fee\u6539|\u6539\u6210|\u6539\u4e3a|\u6362\u6210|\u66ff\u6362|\u66ff\u6362\u6210|\u66ff\u6362\u4e3a|\u66f4\u65b0)(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)$",
                candidate,
                flags=re.IGNORECASE,
            )
        ]
        if school_candidates:
            school = school_candidates[-1]

    if not school:
        school = _extract_prefixed_clause_value(
        text,
        (
            "\u6211\u7684\u672c\u79d1\u662f",
            "\u6211\u7684\u672c\u79d1\u9662\u6821\u662f",
            "\u6211\u7684\u672c\u79d1\u5b66\u6821\u662f",
            "\u672c\u79d1\u662f",
            "\u672c\u79d1\u9662\u6821\u662f",
            "\u672c\u79d1\u5b66\u6821\u662f",
            "\u5b66\u6821\u662f",
            "\u6bd5\u4e1a\u4e8e",
            "\u5c31\u8bfb\u4e8e",
            "\u672c\u79d1\u5c31\u8bfb\u4e8e",
            "\u7855\u58eb\u5c31\u8bfb\u4e8e",
            "\u535a\u58eb\u5c31\u8bfb\u4e8e",
        ),
        )
    inferred_major_from_school = ""

    if school:
        school_match = re.search(
            r"([A-Za-z0-9\u4e00-\u9fff\u00b7()锛堬級]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
            school,
            flags=re.IGNORECASE,
        )
        if school_match:
            trailing_text = _clean_text(school[school_match.end():])
            school = _normalize_entity_name(school_match.group(1))
            if trailing_text:
                inferred_major_from_school = _clean_text(re.sub(r"\u4e13\u4e1a$", "", trailing_text))

    if not school and any(
        marker in text
        for marker in (
            "\u6559\u80b2",
            "\u5b66\u6821",
            "\u5927\u5b66",
            "\u5b66\u9662",
            "\u672c\u79d1",
            "\u7855\u58eb",
            "\u535a\u58eb",
            "\u5b66\u5386",
            "\u4e13\u4e1a",
            "\u6bd5\u4e1a",
            "\u5c31\u8bfb",
        )
    ):
        school_patterns = (
            r"(?:\u6211\u7684?(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb)(?:\u662f|\u4e3a)?\s*)?([A-Za-z0-9\u4e00-\u9fff\u00b7()（）]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
            r"([A-Za-z0-9\u4e00-\u9fff\u00b7()（）]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))(?:\s*(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f|\u5927\u4e13|\u4e13\u79d1))?",
        )
        for pattern in school_patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if not match:
                continue
            school = _normalize_entity_name(match.group(1))
            if school:
                break

    school = _clean_text(
        re.sub(
            r"(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f|\u5927\u4e13|\u4e13\u79d1)$",
            "",
            school,
        )
    )

    major = _extract_prefixed_clause_value(
        text,
        (
            "\u6211\u7684\u4e13\u4e1a\u662f",
            "\u4e13\u4e1a\u662f",
            "\u5b66\u7684\u662f",
            "\u672c\u79d1\u4e13\u4e1a\u662f",
            "\u7855\u58eb\u4e13\u4e1a\u662f",
            "\u535a\u58eb\u4e13\u4e1a\u662f",
        ),
    )
    if not major:
        major_match = re.search(r"([A-Za-z0-9\u4e00-\u9fff\u00b7()（）/]{2,40})\u4e13\u4e1a", text, flags=re.IGNORECASE)
        if major_match:
            major = _normalize_entity_name(major_match.group(1))

    if school and major:
        major = _clean_text(major.replace(school, "", 1))
        major = _clean_text(
            re.sub(
                r"^(?:\u6211\u5c31\u8bfb\u4e8e|\u6211\u6bd5\u4e1a\u4e8e|\u5c31\u8bfb\u4e8e|\u6bd5\u4e1a\u4e8e|\u6211\u7684\u4e13\u4e1a\u662f|\u4e13\u4e1a\u662f|\u5b66\u7684\u662f)",
                "",
                major,
            )
        )
    if not major and school:
        school_major_match = re.search(
            re.escape(school) + r"\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()锛堬級/]{2,24})\u4e13\u4e1a",
            text,
            flags=re.IGNORECASE,
        )
        if school_major_match:
            major = _normalize_entity_name(school_major_match.group(1))
    if not major and inferred_major_from_school:
        major = inferred_major_from_school

    degree_match = re.search(
        r"(\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|MBA|\u7814\u7a76\u751f|\u5927\u4e13|\u4e13\u79d1)",
        text,
        flags=re.IGNORECASE,
    )
    degree = _clean_text(degree_match.group(1)) if degree_match else ""

    date = ""
    for pattern in (
        r"(?:\u5f00\u59cb\u4e8e|\u5165\u5b66\u4e8e|\u5165\u5b66\u65f6\u95f4(?:\u4e3a|\u662f)?|\u5c31\u8bfb\u65f6\u95f4(?:\u4e3a|\u662f)?)([0-9]{4}[./-][0-9]{1,2}).{0,12}(?:\u6bd5\u4e1a\u4e8e|\u6bd5\u4e1a\u65f6\u95f4(?:\u4e3a|\u662f)?|\u7ed3\u675f\u4e8e)([0-9]{4}[./-][0-9]{1,2})",
        r"([0-9]{4}[./-][0-9]{1,2}\s*(?:-|~|\u81f3|\u5230)\s*(?:[0-9]{4}[./-][0-9]{1,2}|\u81f3\u4eca|\u73b0\u5728))",
        r"([0-9]{4}\s*(?:-|~|\u81f3|\u5230)\s*(?:[0-9]{4}|\u81f3\u4eca|\u73b0\u5728))",
    ):
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            if match.lastindex and match.lastindex >= 2:
                date = _clean_text(f"{match.group(1)} - {match.group(2)}")
            else:
                date = _clean_text(match.group(1))
            break

    item = {
        "school": school,
        "major": major,
        "degree": degree,
        "date": date,
    }
    if not any(item.values()):
        return None
    return item


def _extract_obvious_education_item_from_text(user_text: str) -> Dict[str, Any] | None:
    text = _clean_multiline_text(user_text)
    if not text:
        return None

    school = ""
    major = ""
    date = ""

    degree_match = re.search(
        r"(\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|MBA|\u7814\u7a76\u751f|\u5927\u4e13|\u4e13\u79d1)",
        text,
        flags=re.IGNORECASE,
    )
    degree = _clean_text(degree_match.group(1)) if degree_match else ""

    for pattern in (
        r"(?:\u4fee\u6539|\u6539\u4e3a|\u6539\u6210|\u6362\u6210|\u66ff\u6362\u4e3a|\u66ff\u6362\u6210|\u66ff\u6362|\u66f4\u65b0)(?:\u6211\u7684)?(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)\s*(?:\u4e3a|\u6210)?\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"(?:\u628a)?(?:\u6211\u7684)?(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)\s*(?:\u4fee\u6539\u4e3a|\u6539\u4e3a|\u6539\u6210|\u6362\u6210|\u66ff\u6362\u4e3a|\u66ff\u6362\u6210|\u66f4\u65b0\u4e3a)\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"(?:\u6211(?:\u7684)?(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f)?|(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f))?\s*(?:\u5c31\u8bfb\u4e8e|\u6bd5\u4e1a\u4e8e)\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"(?:\u6211\u7684\u672c\u79d1\u662f|\u6211\u7684\u672c\u79d1\u9662\u6821\u662f|\u6211\u7684\u672c\u79d1\u5b66\u6821\u662f|\u672c\u79d1\u662f|\u672c\u79d1\u9662\u6821\u662f|\u672c\u79d1\u5b66\u6821\u662f|\u5b66\u6821\u662f)\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
    ):
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        school = _normalize_entity_name(match.group(1))
        if school:
            break

    school = _clean_text(
        re.sub(
            r"(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f|\u5927\u4e13|\u4e13\u79d1)$",
            "",
            school,
        )
    )

    if school:
        school_major_match = re.search(
            re.escape(school) + r"\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()/]{2,24})\u4e13\u4e1a",
            text,
            flags=re.IGNORECASE,
        )
        if school_major_match:
            major = _clean_education_major_candidate(school_major_match.group(1), school)

    if not major:
        major = _clean_education_major_candidate(
            _extract_prefixed_clause_value(
                text,
                (
                    "\u6211\u7684\u4e13\u4e1a\u662f",
                    "\u4e13\u4e1a\u662f",
                    "\u4e13\u4e1a\u4e3a",
                    "\u5b66\u7684\u662f",
                    "\u4e3b\u4fee",
                    "\u672c\u79d1\u4e13\u4e1a\u662f",
                    "\u7855\u58eb\u4e13\u4e1a\u662f",
                    "\u535a\u58eb\u4e13\u4e1a\u662f",
                ),
            ),
            school,
        )

    if not major:
        major_match = re.search(
            r"([A-Za-z0-9\u4e00-\u9fff\u00b7()/]{2,40})\u4e13\u4e1a",
            text,
            flags=re.IGNORECASE,
        )
        if major_match:
            major = _clean_education_major_candidate(major_match.group(1), school)

    range_match = re.search(
        r"([0-9]{4}[./-][0-9]{1,2})\s*(?:-|~|\uFF5E|\u81f3|\u5230)\s*([0-9]{4}[./-][0-9]{1,2}|\u81f3\u4eca|\u73b0\u5728)",
        text,
        flags=re.IGNORECASE,
    )
    if range_match:
        date = _normalize_date_text(f"{range_match.group(1)} - {range_match.group(2)}")
    else:
        start_match = re.search(
            r"(?:\u5f00\u59cb\u4e8e|\u5165\u5b66\u4e8e|\u5165\u5b66\u65f6\u95f4(?:\u4e3a|\u662f)?|\u5c31\u8bfb\u65f6\u95f4(?:\u4e3a|\u662f)?)([0-9]{4}[./-][0-9]{1,2})",
            text,
            flags=re.IGNORECASE,
        )
        end_match = re.search(
            r"(?:\u6bd5\u4e1a\u4e8e|\u6bd5\u4e1a\u65f6\u95f4(?:\u4e3a|\u662f)?|\u7ed3\u675f\u4e8e|\u6bd5\u4e1a)([0-9]{4}[./-][0-9]{1,2})",
            text,
            flags=re.IGNORECASE,
        )
        if start_match and end_match:
            date = _normalize_date_text(f"{start_match.group(1)} - {end_match.group(1)}")
        elif start_match:
            date = _normalize_date_text(start_match.group(1))
        elif end_match:
            date = _normalize_date_text(end_match.group(1))

    item = {
        "school": school,
        "major": major,
        "degree": degree,
        "date": date,
    }
    if not any(item.values()):
        return None
    return item


def _supplement_education_from_user_text(
    reviewed_payload: Dict[str, Any],
    user_text: str,
    *,
    base_resume: ResumeDocument | None = None,
    history: List[Dict[str, str]] | None = None,
) -> None:
    extracted_education = _extract_obvious_education_item_from_text(user_text)
    if extracted_education is None:
        return

    normalized_item = _normalize_education_item(extracted_education)
    if normalized_item is None:
        return

    existing_education = reviewed_payload.get("education")
    if not isinstance(existing_education, list):
        reviewed_payload["education"] = [normalized_item]
        return

    base_education = []
    if isinstance(base_resume, dict):
        base_education = normalize_resume_document(base_resume).get("education", [])

    context_source = base_education or existing_education
    context_index = _select_education_context_index(
        context_source,
        normalized_item,
        history,
        user_text=user_text,
    )
    if context_index >= 0 and context_index < len(context_source):
        context_item = _normalize_education_item(context_source[context_index])
        if context_item is not None:
            normalized_item = _merge_education_pair(normalized_item, context_item)

    target_education = existing_education
    if _looks_like_education_edit_command(user_text):
        target_education = deepcopy(base_education or existing_education)
        if context_index >= 0 and context_index < len(target_education):
            target_education[context_index] = _merge_education_pair(
                normalized_item,
                target_education[context_index] if isinstance(target_education[context_index], dict) else {},
            )
            reviewed_payload["education"] = _collapse_education_items(target_education)
            return

    reviewed_payload["education"] = _upsert_education_items(target_education, [normalized_item])


def _extract_project_date_from_text(text: str) -> str:
    patterns = (
        r"(?:项目时间|项目周期|时间|周期)\s*(?:在|是|为)?\s*([0-9]{4}[./-][0-9]{1,2}(?:\s*(?:-|~|至|到)\s*[0-9]{4}[./-][0-9]{1,2})?)",
        r"([0-9]{4}[./-][0-9]{1,2}\s*(?:-|~|至|到)\s*[0-9]{4}[./-][0-9]{1,2})",
        r"(?:我于|于|在)\s*([0-9]{4}[./-][0-9]{1,2})(?=(?:在|参与|进行|开展|负责|，|。|,|$))",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return _clean_text(match.group(1))
    return ""


def _extract_project_title_from_text(text: str) -> str:
    patterns = (
        r"(?:项目经历\s*(?:叫做|叫|名为|名称是|是|为)?|项目(?:名称|名)?\s*(?:叫做|叫|名为|是|为)?|项目)\s*[:：]?\s*([A-Za-z0-9\u4e00-\u9fff·《》“”‘’【】（）()/_\-]{2,40})(?=(?:，|。|,|\n|我担任|担任的角色|担任的是|角色是|时间|周期|负责|$))",
        r"在\s*([A-Za-z0-9\u4e00-\u9fff某·《》“”‘’【】（）()/_\-]{2,20})\s*(?:进行|开展|参与)\s*([A-Za-z0-9\u4e00-\u9fff·《》“”‘’【】（）()/_\-]{2,24}(?:行动|项目|系统|平台|建设|开发|测试|演练))(?=(?:，|。|,|\n|我担任|担任|角色|时间|周期|负责|$))",
        r"(?:做过|参与过|有)\s*([A-Za-z0-9\u4e00-\u9fff·《》“”‘’【】（）()/_\-]{2,40})(?=(?:项目|行动|平台|系统|网站|小程序))",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        if match.lastindex and match.lastindex >= 2:
            candidate = _clean_text(f"{match.group(1)}{match.group(2)}")
        else:
            candidate = match.group(1)
        candidate = _normalize_project_title_candidate(candidate)
        if candidate:
            return candidate
    return ""


def _extract_project_role_from_text(text: str) -> str:
    patterns = (
        r"(?:担任的角色|担任角色|项目角色|角色)\s*(?:是|为)?\s*([A-Za-z0-9\u4e00-\u9fff·/_\-]{2,24})(?=(?:，|。|,|\n|负责|时间|周期|$))",
        r"(?:我担任|担任|任职)\s*(?:的)?(?:角色)?\s*(?:是|为)?\s*([A-Za-z0-9\u4e00-\u9fff·/_\-]{2,24})(?=(?:，|。|,|\n|负责|时间|周期|$))",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        candidate = _normalize_project_role_candidate(match.group(1))
        if candidate:
            return candidate
    return ""


def _normalize_project_title_candidate(value: Any) -> str:
    candidate = _normalize_entity_name(value)
    candidate = re.sub(r"^(?:项目经历|项目经验|项目)\s*", "", candidate, flags=re.IGNORECASE)
    candidate = _clean_text(candidate.strip("，。,.；;:："))
    if not candidate or candidate in GENERIC_PROJECT_TITLES:
        return ""
    return candidate


def _normalize_project_role_candidate(value: Any) -> str:
    candidate = _normalize_entity_name(value)
    candidate = re.sub(r"^(?:的|的是|是|为)+", "", candidate, flags=re.IGNORECASE)
    return _clean_text(candidate.strip("，。,.；;:："))


def _extract_obvious_project_item_from_text(user_text: str) -> Dict[str, Any] | None:
    text = _clean_multiline_text(user_text)
    if not text or "项目" not in text:
        return None

    name = _extract_project_title_from_text(text)
    role = _extract_project_role_from_text(text)
    date = _extract_project_date_from_text(text)

    if not name:
        fallback_name_match = re.search(
            r"([^\n，。；]{2,40}?(?:\u62a4\u7f51\u884c\u52a8|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3))",
            text,
            flags=re.IGNORECASE,
        )
        if fallback_name_match:
            fallback_name = fallback_name_match.group(1)
            fallback_name = re.sub(r"^(?:\u6211\u6709\u9879\u76ee\u7ecf\u5386[，,]?)", "", fallback_name)
            fallback_name = _normalize_project_title_candidate(fallback_name)
            if fallback_name:
                name = fallback_name
    if not name:
        name = _infer_project_title_from_text_fallback(text)

    if not name and not role and not date:
        return None
    return {
        "name": name,
        "role": role,
        "date": date,
        "descriptions": [],
    }


def _supplement_project_experience_from_user_text(reviewed_payload: Dict[str, Any], user_text: str) -> None:
    extracted_project = _extract_obvious_project_item_from_text(user_text)
    if extracted_project is None:
        return

    normalized_item = _normalize_experience_item(
        extracted_project,
        kind="projects",
        warnings=[],
    )
    if normalized_item is None:
        return

    existing_projects = reviewed_payload.get("projects")
    if not isinstance(existing_projects, list):
        reviewed_payload["projects"] = [normalized_item]
        return

    if not existing_projects:
        reviewed_payload["projects"] = [normalized_item]
        return

    first_item = existing_projects[0] if isinstance(existing_projects[0], dict) else {}
    existing_name = _normalize_project_title_candidate(first_item.get("name"))
    existing_role = _normalize_project_role_candidate(first_item.get("role"))
    merged_item = {
        "name": existing_name or normalized_item.get("name", ""),
        "role": existing_role or normalized_item.get("role", ""),
        "date": _clean_text(first_item.get("date")) or normalized_item.get("date", ""),
        "descriptions": first_item.get("descriptions") if isinstance(first_item.get("descriptions"), list) else [],
    }
    if _safe_json_dumps(first_item) != _safe_json_dumps(merged_item):
        existing_projects[0] = merged_item


def _normalize_project_title_candidate(value: Any) -> str:
    candidate = _normalize_entity_name(value)
    candidate = re.sub(
        r"^(?:\u5173\u4e8e\u9879\u76ee\u7ecf\u5386|[\u8fd9\u8be5]\u4e2a\u9879\u76ee|[\u5728\u9879\u76ee\u4e2d]+|(?:\u9879\u76ee\u7ecf\u5386|\u9879\u76ee\u7ecf\u9a8c|\u9879\u76ee\u540d\u79f0|\u9879\u76ee\u540d|\u9879\u76ee))\s*",
        "",
        candidate,
        flags=re.IGNORECASE,
    )
    candidate = _clean_text(candidate.strip("，。,.：:;；"))
    if not candidate or candidate in GENERIC_PROJECT_TITLES:
        return ""
    if re.search(r"(?:\u89d2\u8272|\u62c5\u4efb|\u8d1f\u8d23|\u65f6\u95f4|\u5468\u671f|\u63cf\u8ff0)", candidate, flags=re.IGNORECASE):
        return ""
    return candidate


def _normalize_project_role_candidate(value: Any) -> str:
    candidate = _normalize_entity_name(value)
    candidate = re.sub(r"^(?:\u7684|\u662f|\u4e3a|role\s*(?:is|=))\s*", "", candidate, flags=re.IGNORECASE)
    candidate = _clean_text(candidate.strip("，。,.：:;；"))
    if re.search(r"(?:\u9879\u76ee|\u7ecf\u5386|\u65f6\u95f4|\u5468\u671f)", candidate, flags=re.IGNORECASE):
        return ""
    return candidate


def _extract_project_date_from_text(text: str) -> str:
    range_match = re.search(
        r"([0-9]{4}[./-][0-9]{1,2})\s*(?:-|~|\uFF5E|\u81f3|\u5230)\s*([0-9]{4}[./-][0-9]{1,2})",
        text,
        flags=re.IGNORECASE,
    )
    if range_match:
        return _normalize_date_text(f"{range_match.group(1)} - {range_match.group(2)}")

    for pattern in (
        r"(?:\u9879\u76ee\u65f6\u95f4|\u9879\u76ee\u5468\u671f|\u65f6\u95f4|\u5468\u671f)\s*(?:\u4e3a|\u662f)?\s*([0-9]{4}[./-][0-9]{1,2})",
        r"(?:\u6211\u4e8e|\u4e8e)\s*([0-9]{4}[./-][0-9]{1,2})(?=[^0-9]{0,8}(?:\u53c2\u52a0|\u53c2\u4e0e|\u8fdb\u884c|\u5f00\u5c55|\u8d1f\u8d23|\u62c5\u4efb))",
    ):
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return _normalize_date_text(match.group(1))
    return ""


def _extract_project_title_from_text(text: str) -> str:
    patterns = (
        r"(?:\u9879\u76ee\u7ecf\u5386.*?(?:\u53eb\u505a|\u53eb|\u540d\u79f0(?:\u662f|\u4e3a)|\u662f)|\u9879\u76ee(?:\u540d\u79f0|\u540d)?\s*(?:\u53eb\u505a|\u53eb|\u540d\u79f0(?:\u662f|\u4e3a)|\u662f))\s*([^\n，。；]{2,40})",
        r"(?:\u53c2\u52a0\u4e86|\u53c2\u52a0\u8fc7|\u53c2\u4e0e\u4e86|\u53c2\u4e0e\u8fc7|\u505a\u8fc7|\u8d1f\u8d23\u8fc7)\s*([^\n，。；]{2,40}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
        r"([^\n，。；]{2,40}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        candidate = _normalize_project_title_candidate(match.group(1))
        if candidate:
            return candidate
    return ""


def _extract_project_role_from_text(text: str) -> str:
    patterns = (
        r"(?:\u9879\u76ee\u4e2d\u7684\u89d2\u8272|\u9879\u76ee\u89d2\u8272|\u62c5\u4efb(?:\u7684)?(?:\u89d2\u8272)?|\u89d2\u8272)\s*(?:\u662f|\u4e3a)?\s*([^\n，。；]{2,24})",
        r"(?:\u6211\u5728\u9879\u76ee\u4e2d|\u5728\u9879\u76ee\u4e2d)\s*(?:\u62c5\u4efb|\u8d1f\u8d23)\s*([^\n，。；]{2,24})",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        candidate = _normalize_project_role_candidate(match.group(1))
        if candidate:
            return candidate
    return ""


def _looks_like_project_followup_statement(user_text: str) -> bool:
    text = _clean_multiline_text(user_text)
    if not text:
        return False
    return re.search(
        r"(?:\u8be5\u9879\u76ee|\u8fd9\u4e2a\u9879\u76ee|\u5728\u9879\u76ee\u4e2d|\u9879\u76ee\u4e2d\u7684|\u9879\u76ee\u89d2\u8272|\u9879\u76ee\u65f6\u95f4|\u9879\u76ee\u5468\u671f)",
        text,
        flags=re.IGNORECASE,
    ) is not None


def _merge_project_pair(preferred: Dict[str, Any], fallback: Dict[str, Any]) -> Dict[str, Any]:
    preferred_descriptions = preferred.get("descriptions") if isinstance(preferred.get("descriptions"), list) else []
    fallback_descriptions = fallback.get("descriptions") if isinstance(fallback.get("descriptions"), list) else []
    return {
        "name": _normalize_project_title_candidate(preferred.get("name"))
        or _normalize_project_title_candidate(fallback.get("name")),
        "role": _normalize_project_role_candidate(preferred.get("role"))
        or _normalize_project_role_candidate(fallback.get("role")),
        "date": _normalize_date_text(preferred.get("date"))
        or _normalize_date_text(fallback.get("date")),
        "descriptions": preferred_descriptions or fallback_descriptions,
    }


def _select_project_context_index(
    existing_projects: List[Dict[str, Any]],
    incoming_item: Dict[str, Any],
    history: List[Dict[str, str]] | None = None,
    user_text: str = "",
) -> int:
    normalized_existing = [
        item
        for item in (
            _normalize_experience_item(entry, kind="projects", warnings=[])
            for entry in existing_projects
        )
        if item is not None
    ]
    if not normalized_existing:
        return -1

    incoming_name = _normalize_project_title_candidate(incoming_item.get("name"))
    incoming_role = _normalize_project_role_candidate(incoming_item.get("role"))
    incoming_date = _normalize_date_text(incoming_item.get("date"))

    if incoming_name:
        exact_matches = [
            index for index, item in enumerate(normalized_existing)
            if _normalize_project_title_candidate(item.get("name")) == incoming_name
        ]
        if len(exact_matches) == 1:
            return exact_matches[0]
        return -1

    normalized_history = history if isinstance(history, list) else []
    for message in reversed(normalized_history):
        content = _clean_multiline_text(message.get("content"))
        if not content:
            continue
        matched_indices = [
            index
            for index, item in enumerate(normalized_existing)
            if item.get("name") and _clean_text(item["name"]) in content
        ]
        if len(matched_indices) == 1:
            return matched_indices[0]

    if _looks_like_project_followup_statement(user_text):
        if incoming_role:
            missing_role_matches = [
                index for index, item in enumerate(normalized_existing)
                if not _normalize_project_role_candidate(item.get("role"))
            ]
            if len(missing_role_matches) == 1:
                return missing_role_matches[0]
        if incoming_date:
            missing_date_matches = [
                index for index, item in enumerate(normalized_existing)
                if not _normalize_date_text(item.get("date"))
            ]
            if len(missing_date_matches) == 1:
                return missing_date_matches[0]

    if len(normalized_existing) == 1 and (incoming_role or incoming_date or _looks_like_project_followup_statement(user_text)):
        return 0

    return -1


def _infer_project_title_from_text_fallback(text: str) -> str:
    suffixes = (
        "\u62a4\u7f51\u884c\u52a8",
        "\u7cfb\u7edf",
        "\u5e73\u53f0",
        "\u7f51\u7ad9",
        "\u5c0f\u7a0b\u5e8f",
        "\u6f14\u7ec3",
        "\u5f00\u53d1",
        "\u6d4b\u8bd5",
        "\u5efa\u8bbe",
    )
    for suffix in suffixes:
        match = re.search(rf"([^\n，。；]{{0,28}}){re.escape(suffix)}", text, flags=re.IGNORECASE)
        if not match:
            continue
        prefix = match.group(1)
        for delimiter in ("\n", "\u3002", "\uff0c", ",", "\uff1b", ";"):
            index = prefix.rfind(delimiter)
            if index >= 0:
                prefix = prefix[index + 1:]
                break
        prefix = re.sub(r"^(?:\u6211\u6709\u9879\u76ee\u7ecf\u5386\s*)", "", prefix)
        prefix = re.sub(r"^(?:\u6211\u4e8e[0-9./-]+\s*)?\u5728", "", prefix)
        prefix = re.sub(r"(?:\u53c2\u52a0|\u53c2\u4e0e|\u8fdb\u884c|\u5f00\u5c55)$", "", prefix)
        candidate = _normalize_project_title_candidate(f"{prefix}{suffix}")
        if candidate:
            return candidate
    return ""


def _extract_obvious_project_item_from_text(user_text: str) -> Dict[str, Any] | None:
    text = _clean_multiline_text(user_text)
    if not text:
        return None
    if "\u9879\u76ee" not in text and not re.search(r"(?:\u62a4\u7f51\u884c\u52a8|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3)", text):
        return None

    name = _extract_project_title_from_text(text) or _infer_project_title_from_text_fallback(text)
    role = _extract_project_role_from_text(text)
    date = _extract_project_date_from_text(text)

    if not name and not role and not date:
        return None
    return {
        "name": name,
        "role": role,
        "date": date,
        "descriptions": [],
    }


def _supplement_project_experience_from_user_text(
    reviewed_payload: Dict[str, Any],
    user_text: str,
    *,
    base_resume: ResumeDocument | None = None,
    history: List[Dict[str, str]] | None = None,
) -> None:
    extracted_project = _extract_obvious_project_item_from_text(user_text)
    if extracted_project is None:
        return

    normalized_item = _normalize_experience_item(
        extracted_project,
        kind="projects",
        warnings=[],
    )
    if normalized_item is None:
        return

    existing_projects = reviewed_payload.get("projects")
    if not isinstance(existing_projects, list):
        existing_projects = []

    base_projects = []
    if isinstance(base_resume, dict):
        base_projects = normalize_resume_document(base_resume).get("projects", [])

    context_source = base_projects or existing_projects
    context_index = _select_project_context_index(
        context_source,
        normalized_item,
        history,
        user_text=user_text,
    )

    if context_index >= 0 and context_index < len(context_source):
        context_item = _normalize_experience_item(
            context_source[context_index],
            kind="projects",
            warnings=[],
        )
        if context_item is not None:
            merged_item = _merge_project_pair(normalized_item, context_item)
            target_projects = deepcopy(base_projects or existing_projects)
            target_projects[context_index] = merged_item
            reviewed_payload["projects"] = [
                item
                for item in (
                    _normalize_experience_item(entry, kind="projects", warnings=[])
                    for entry in target_projects
                )
                if item is not None
            ]
            return

    if not existing_projects:
        reviewed_payload["projects"] = [normalized_item]
        return

    first_item = existing_projects[0] if isinstance(existing_projects[0], dict) else {}
    merged_item = _merge_project_pair(normalized_item, first_item)
    if _safe_json_dumps(first_item) != _safe_json_dumps(merged_item):
        existing_projects[0] = merged_item


def _extract_obvious_education_item_from_text(user_text: str) -> Dict[str, Any] | None:
    text = _clean_multiline_text(user_text)
    if not text:
        return None

    school = ""
    major = ""
    date = ""

    degree_match = re.search(
        r"(\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|MBA|\u7814\u7a76\u751f|\u5927\u4e13|\u4e13\u79d1)",
        text,
        flags=re.IGNORECASE,
    )
    degree = _clean_text(degree_match.group(1)) if degree_match else ""

    for pattern in (
        r"(?:\u4fee\u6539|\u6539\u4e3a|\u6539\u6210|\u6362\u6210|\u66ff\u6362\u4e3a|\u66ff\u6362\u6210|\u66ff\u6362|\u66f4\u65b0)(?:\u6211\u7684)?(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)\s*(?:\u4e3a|\u6210)?\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"(?:\u628a)?(?:\u6211\u7684)?(?:\u5b66\u6821|\u5927\u5b66|\u9662\u6821)\s*(?:\u4fee\u6539\u4e3a|\u6539\u4e3a|\u6539\u6210|\u6362\u6210|\u66ff\u6362\u4e3a|\u66ff\u6362\u6210|\u66f4\u65b0\u4e3a)\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"(?:\u6211(?:\u7684)?(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f)?|(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f))?\s*(?:\u5c31\u8bfb\u4e8e|\u6bd5\u4e1a\u4e8e)\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"(?:\u6211\u7684\u672c\u79d1\u662f|\u6211\u7684\u672c\u79d1\u9662\u6821\u662f|\u6211\u7684\u672c\u79d1\u5b66\u6821\u662f|\u672c\u79d1\u662f|\u672c\u79d1\u9662\u6821\u662f|\u672c\u79d1\u5b66\u6821\u662f|\u5b66\u6821\u662f)\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
        r"([A-Za-z0-9\u4e00-\u9fff\u00b7()]{2,40}?(?:\u5927\u5b66|\u5b66\u9662|\u5b66\u6821))",
    ):
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        school = _normalize_entity_name(match.group(1))
        if school:
            break

    school = _clean_text(
        re.sub(
            r"(?:\u672c\u79d1|\u7855\u58eb|\u535a\u58eb|\u7814\u7a76\u751f|\u5927\u4e13|\u4e13\u79d1)$",
            "",
            school,
        )
    )

    if school:
        school_major_match = re.search(
            re.escape(school) + r"\s*([A-Za-z0-9\u4e00-\u9fff\u00b7()/]{2,24})\u4e13\u4e1a",
            text,
            flags=re.IGNORECASE,
        )
        if school_major_match:
            major = _clean_education_major_candidate(school_major_match.group(1), school)

    if not major:
        major = _clean_education_major_candidate(
            _extract_prefixed_clause_value(
                text,
                (
                    "\u6211\u7684\u4e13\u4e1a\u662f",
                    "\u4e13\u4e1a\u662f",
                    "\u4e13\u4e1a\u4e3a",
                    "\u5b66\u7684\u662f",
                    "\u4e3b\u4fee",
                    "\u672c\u79d1\u4e13\u4e1a\u662f",
                    "\u7855\u58eb\u4e13\u4e1a\u662f",
                    "\u535a\u58eb\u4e13\u4e1a\u662f",
                ),
            ),
            school,
        )

    if not major:
        major_match = re.search(
            r"([A-Za-z0-9\u4e00-\u9fff\u00b7()/]{2,40})\u4e13\u4e1a",
            text,
            flags=re.IGNORECASE,
        )
        if major_match:
            major = _clean_education_major_candidate(major_match.group(1), school)

    range_match = re.search(
        r"([0-9]{4}[./-][0-9]{1,2})\s*(?:-|~|\uFF5E|\u81f3|\u5230)\s*([0-9]{4}[./-][0-9]{1,2}|\u81f3\u4eca|\u73b0\u5728)",
        text,
        flags=re.IGNORECASE,
    )
    if range_match:
        date = _normalize_date_text(f"{range_match.group(1)}-{range_match.group(2)}")
    else:
        start_match = re.search(
            r"(?:\u5f00\u59cb\u4e8e|\u5165\u5b66\u4e8e|\u5165\u5b66\u65f6\u95f4(?:\u4e3a|\u662f)?|\u5c31\u8bfb\u65f6\u95f4(?:\u4e3a|\u662f)?)([0-9]{4}[./-][0-9]{1,2})",
            text,
            flags=re.IGNORECASE,
        ) or re.search(
            r"([0-9]{4}[./-][0-9]{1,2})(?=\s*(?:\u5165\u5b66|\u5f00\u59cb))",
            text,
            flags=re.IGNORECASE,
        )
        end_match = re.search(
            r"(?:\u6bd5\u4e1a\u4e8e|\u6bd5\u4e1a\u65f6\u95f4(?:\u4e3a|\u662f)?|\u7ed3\u675f\u4e8e|\u6bd5\u4e1a)([0-9]{4}[./-][0-9]{1,2})",
            text,
            flags=re.IGNORECASE,
        ) or re.search(
            r"([0-9]{4}[./-][0-9]{1,2})(?=\s*(?:\u6bd5\u4e1a|\u7ed3\u675f))",
            text,
            flags=re.IGNORECASE,
        )
        if start_match and end_match:
            date = _normalize_date_text(f"{start_match.group(1)}-{end_match.group(1)}")
        elif start_match:
            date = _normalize_date_text(start_match.group(1))
        elif end_match:
            date = _normalize_date_text(end_match.group(1))

    item = {
        "school": school,
        "major": major,
        "degree": degree,
        "date": date,
    }
    if not any(item.values()):
        return None
    return item


def _normalize_project_title_candidate(value: Any) -> str:
    candidate = _normalize_entity_name(value)
    candidate = re.sub(
        r"^(?:\u5173\u4e8e\u9879\u76ee\u7ecf\u5386|(?:\u8fd9|\u8be5)\u4e2a\u9879\u76ee|\u6211\u5728\u9879\u76ee\u4e2d|\u6211\u5728\u9879\u76ee|\u5728\u9879\u76ee\u4e2d|\u5728\u9879\u76ee|(?:\u9879\u76ee\u7ecf\u5386|\u9879\u76ee\u7ecf\u9a8c|\u9879\u76ee\u540d\u79f0|\u9879\u76ee\u540d|\u9879\u76ee))\s*",
        "",
        candidate,
        flags=re.IGNORECASE,
    )
    candidate = re.sub(r"^(?:\u6211\u4e8e[0-9./-]+\s*)?\u5728", "", candidate, flags=re.IGNORECASE)
    candidate = re.sub(r"(?:\u8fdb\u884c|\u5f00\u5c55|\u53c2\u4e0e)", "", candidate, flags=re.IGNORECASE)
    candidate = _clean_text(candidate.strip("，。,.：:;；"))
    if not candidate or candidate in GENERIC_PROJECT_TITLES:
        return ""
    if re.fullmatch(r"\u6211\u6709\u9879\u76ee(?:\u7ecf\u5386)?", candidate):
        return ""
    if re.search(r"(?:\u89d2\u8272|\u62c5\u4efb|\u8d1f\u8d23|\u65f6\u95f4|\u5468\u671f|\u63cf\u8ff0)", candidate, flags=re.IGNORECASE):
        return ""
    return candidate


def _normalize_project_role_candidate(value: Any) -> str:
    candidate = _normalize_entity_name(value)
    candidate = re.sub(r"^(?:\u7684|\u662f|\u4e3a|role\s*(?:is|=))\s*", "", candidate, flags=re.IGNORECASE)
    candidate = _clean_text(candidate.strip("，。,.：:;；"))
    if re.search(r"(?:\u9879\u76ee|\u7ecf\u5386|\u65f6\u95f4|\u5468\u671f)", candidate, flags=re.IGNORECASE):
        return ""
    return candidate


def _extract_project_date_from_text(text: str) -> str:
    range_match = re.search(
        r"([0-9]{4}[./-][0-9]{1,2})\s*(?:-|~|\uFF5E|\u81f3|\u5230)\s*([0-9]{4}[./-][0-9]{1,2})",
        text,
        flags=re.IGNORECASE,
    )
    if range_match:
        return _normalize_date_text(f"{range_match.group(1)}-{range_match.group(2)}")

    for pattern in (
        r"(?:\u9879\u76ee\u65f6\u95f4|\u9879\u76ee\u5468\u671f|\u65f6\u95f4|\u5468\u671f)\s*(?:\u4e3a|\u662f|\u5728)?\s*([0-9]{4}[./-][0-9]{1,2})",
        r"(?:\u6211\u4e8e|\u4e8e)\s*([0-9]{4}[./-][0-9]{1,2})(?=[^0-9]{0,8}(?:\u53c2\u52a0|\u53c2\u4e0e|\u8fdb\u884c|\u5f00\u5c55|\u8d1f\u8d23|\u62c5\u4efb))",
    ):
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return _normalize_date_text(match.group(1))
    return ""


def _extract_project_title_from_text(text: str) -> str:
    patterns = (
        r"(?:\u9879\u76ee\u7ecf\u5386|\u9879\u76ee)(?:\u53eb\u505a|\u53eb)\s*([^\n，。；]{2,40})",
        r"(?:\u9879\u76ee(?:\u540d\u79f0|\u540d)?\s*(?:\u53eb\u505a|\u53eb|\u540d\u79f0(?:\u662f|\u4e3a)|\u4e3a)|\u9879\u76ee\u540d\u79f0(?:\u662f|\u4e3a))\s*([^\n，。；]{2,40})",
        r"(?:\u53c2\u52a0\u4e86|\u53c2\u52a0\u8fc7|\u53c2\u4e0e\u4e86|\u53c2\u4e0e\u8fc7|\u505a\u8fc7|\u8d1f\u8d23\u8fc7)\s*([^\n，。；]{2,40}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
        r"\u5728\s*([^\n，。；]{2,20}?)\s*(?:\u8fdb\u884c|\u5f00\u5c55|\u53c2\u4e0e)\s*([^\n，。；]{2,24}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
        r"(?:\u5f00\u53d1\u4e86|\u5b9e\u73b0\u4e86|\u8bbe\u8ba1\u4e86)\s*([^\n，。；]{2,40}?(?:\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u9879\u76ee))",
        r"([^\n，。；]{2,40}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        candidate = match.group(1) if not match.lastindex or match.lastindex == 1 else f"{match.group(1)}{match.group(2)}"
        candidate = _normalize_project_title_candidate(candidate)
        if candidate:
            return candidate
    return ""


def _extract_project_role_from_text(text: str) -> str:
    patterns = (
        r"(?:\u9879\u76ee\u4e2d\u7684\u89d2\u8272|\u9879\u76ee\u89d2\u8272|\u62c5\u4efb(?:\u7684)?(?:\u89d2\u8272)?|\u89d2\u8272)\s*(?:\u662f|\u4e3a)?\s*([^\n，。；]{2,24})",
        r"(?:\u6211\u5728\u9879\u76ee\u4e2d|\u5728\u9879\u76ee\u4e2d)\s*(?:\u62c5\u4efb|\u8d1f\u8d23)\s*([^\n，。；]{2,24})",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        candidate = _normalize_project_role_candidate(match.group(1))
        if candidate:
            return candidate
    return ""


def _looks_like_project_followup_statement(user_text: str) -> bool:
    text = _clean_multiline_text(user_text)
    if not text:
        return False
    return re.search(
        r"(?:\u8be5\u9879\u76ee|\u8fd9\u4e2a\u9879\u76ee|\u5728\u9879\u76ee\u4e2d|\u9879\u76ee\u4e2d\u7684|\u9879\u76ee\u89d2\u8272|\u9879\u76ee\u65f6\u95f4|\u9879\u76ee\u5468\u671f)",
        text,
        flags=re.IGNORECASE,
    ) is not None


def _merge_project_pair(preferred: Dict[str, Any], fallback: Dict[str, Any]) -> Dict[str, Any]:
    preferred_descriptions = preferred.get("descriptions") if isinstance(preferred.get("descriptions"), list) else []
    fallback_descriptions = fallback.get("descriptions") if isinstance(fallback.get("descriptions"), list) else []
    return {
        "name": _normalize_project_title_candidate(preferred.get("name"))
        or _normalize_project_title_candidate(fallback.get("name")),
        "role": _normalize_project_role_candidate(preferred.get("role"))
        or _normalize_project_role_candidate(fallback.get("role")),
        "date": _normalize_date_text(preferred.get("date"))
        or _normalize_date_text(fallback.get("date")),
        "descriptions": preferred_descriptions or fallback_descriptions,
    }


def _select_project_context_index(
    existing_projects: List[Dict[str, Any]],
    incoming_item: Dict[str, Any],
    history: List[Dict[str, str]] | None = None,
    user_text: str = "",
) -> int:
    normalized_existing = [
        item
        for item in (
            _normalize_experience_item(entry, kind="projects", warnings=[])
            for entry in existing_projects
        )
        if item is not None
    ]
    if not normalized_existing:
        return -1

    incoming_name = _normalize_project_title_candidate(incoming_item.get("name"))
    incoming_role = _normalize_project_role_candidate(incoming_item.get("role"))
    incoming_date = _normalize_date_text(incoming_item.get("date"))

    if incoming_name:
        exact_matches = [
            index for index, item in enumerate(normalized_existing)
            if _normalize_project_title_candidate(item.get("name")) == incoming_name
        ]
        if len(exact_matches) == 1:
            return exact_matches[0]
        return -1

    normalized_history = history if isinstance(history, list) else []
    for message in reversed(normalized_history):
        content = _clean_multiline_text(message.get("content"))
        if not content:
            continue
        matched_indices = [
            index
            for index, item in enumerate(normalized_existing)
            if item.get("name") and _clean_text(item["name"]) in content
        ]
        if len(matched_indices) == 1:
            return matched_indices[0]

    if _looks_like_project_followup_statement(user_text):
        if incoming_role:
            missing_role_matches = [
                index for index, item in enumerate(normalized_existing)
                if not _normalize_project_role_candidate(item.get("role"))
            ]
            if len(missing_role_matches) == 1:
                return missing_role_matches[0]
        if incoming_date:
            missing_date_matches = [
                index for index, item in enumerate(normalized_existing)
                if not _normalize_date_text(item.get("date"))
            ]
            if len(missing_date_matches) == 1:
                return missing_date_matches[0]

    if len(normalized_existing) == 1 and (incoming_role or incoming_date or _looks_like_project_followup_statement(user_text)):
        return 0

    return -1


def _extract_obvious_project_item_from_text(user_text: str) -> Dict[str, Any] | None:
    text = _clean_multiline_text(user_text)
    if not text:
        return None
    if "\u9879\u76ee" not in text and not re.search(r"(?:\u62a4\u7f51\u884c\u52a8|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3)", text):
        return None

    name = _extract_project_title_from_text(text)
    role = _extract_project_role_from_text(text)
    date = _extract_project_date_from_text(text)

    if not name and not role and not date:
        return None
    return {
        "name": name,
        "role": role,
        "date": date,
        "descriptions": [],
    }


def _supplement_project_experience_from_user_text(
    reviewed_payload: Dict[str, Any],
    user_text: str,
    *,
    base_resume: ResumeDocument | None = None,
    history: List[Dict[str, str]] | None = None,
) -> None:
    extracted_project = _extract_obvious_project_item_from_text(user_text)
    if extracted_project is None:
        return

    normalized_item = _normalize_experience_item(
        extracted_project,
        kind="projects",
        warnings=[],
    )
    if normalized_item is None:
        return

    existing_projects = reviewed_payload.get("projects")
    if not isinstance(existing_projects, list):
        existing_projects = []

    base_projects = []
    if isinstance(base_resume, dict):
        base_projects = normalize_resume_document(base_resume).get("projects", [])

    if existing_projects:
        first_existing = _normalize_experience_item(existing_projects[0], kind="projects", warnings=[])
        if first_existing is not None and _normalize_project_title_candidate(first_existing.get("name")) and not _looks_like_project_followup_statement(user_text):
            merged_existing = _merge_project_pair(first_existing, normalized_item)
            if _safe_json_dumps(first_existing) != _safe_json_dumps(merged_existing):
                existing_projects[0] = merged_existing
            return

    context_source = base_projects or existing_projects
    context_index = _select_project_context_index(
        context_source,
        normalized_item,
        history,
        user_text=user_text,
    )
    if context_index >= 0 and context_index < len(context_source):
        context_item = _normalize_experience_item(
            context_source[context_index],
            kind="projects",
            warnings=[],
        )
        if context_item is not None:
            merged_item = _merge_project_pair(normalized_item, context_item)
            target_projects = deepcopy(base_projects or existing_projects)
            target_projects[context_index] = merged_item
            reviewed_payload["projects"] = [
                item
                for item in (
                    _normalize_experience_item(entry, kind="projects", warnings=[])
                    for entry in target_projects
                )
                if item is not None
            ]
            return

    if not existing_projects:
        reviewed_payload["projects"] = [normalized_item]
        return

    first_item = existing_projects[0] if isinstance(existing_projects[0], dict) else {}
    merged_item = _merge_project_pair(normalized_item, first_item)
    if _safe_json_dumps(first_item) != _safe_json_dumps(merged_item):
        existing_projects[0] = merged_item


def _supplement_reviewed_payload_from_user_text(
    reviewed_payload: Dict[str, Any],
    user_text: str,
    *,
    base_resume: ResumeDocument | None = None,
    history: List[Dict[str, str]] | None = None,
) -> Dict[str, Any]:
    supplemented = deepcopy(reviewed_payload)
    direct_honor_items = _extract_direct_honor_items_from_text(user_text)
    if direct_honor_items:
        supplemented["personalInfo"] = _normalize_personal_info({})
        supplemented["education"] = []
        supplemented["internships"] = []
        supplemented["workExperiences"] = []
        supplemented["projects"] = []
        supplemented["campusExperiences"] = []
        supplemented["honors"] = direct_honor_items
        supplemented["skills"] = []
        supplemented["pendingQuestions"] = []
        supplemented["warnings"] = []
        supplemented["lowConfidenceFields"] = []
        return supplemented

    if _is_direct_skill_only_turn(user_text):
        supplemented["personalInfo"] = _normalize_personal_info({})
        supplemented["education"] = []
        supplemented["internships"] = []
        supplemented["workExperiences"] = []
        supplemented["projects"] = []
        supplemented["campusExperiences"] = []
        supplemented["honors"] = []
        supplemented["skills"] = _extract_direct_skill_items_from_text(user_text)
        supplemented["pendingQuestions"] = []
        supplemented["warnings"] = []
        supplemented["lowConfidenceFields"] = []
        return supplemented

    personal_info = supplemented.get("personalInfo", {})
    if not isinstance(personal_info, dict):
        personal_info = {}

    for key, value in _extract_obvious_personal_info_from_text_simple(user_text).items():
        if value and not _clean_text(personal_info.get(key)):
            personal_info[key] = value

    supplemented["personalInfo"] = _normalize_personal_info(personal_info)
    _supplement_education_from_user_text(
        supplemented,
        user_text,
        base_resume=base_resume,
        history=history,
    )
    _supplement_project_experience_from_user_text(
        supplemented,
        user_text,
        base_resume=base_resume,
        history=history,
    )
    supplemented["skills"] = _merge_unique_skill_items(
        _normalize_skills(supplemented.get("skills"), []),
        _extract_obvious_skill_items_from_text(user_text),
    )
    return supplemented


def _normalize_low_confidence_fields(value: Any) -> List[Dict[str, str]]:
    results: List[Dict[str, str]] = []
    if not isinstance(value, list):
        return results
    for item in value:
        if not isinstance(item, dict):
            continue
        normalized = {
            "section": _clean_text(item.get("section")),
            "field": _clean_text(item.get("field")),
            "value": _clean_text(item.get("value")),
            "reason": _clean_text(item.get("reason")),
        }
        if normalized["section"] and normalized["field"] and normalized["value"]:
            results.append(normalized)
    return results


def _route_misclassified_experience(
    item: Dict[str, Any],
    current_section: str,
) -> Literal["internships", "workExperiences", "projects", "campusExperiences"]:
    title = _clean_text(
        item.get("company")
        or item.get("name")
        or item.get("organization")
        or item.get("title")
    )
    role = _clean_text(item.get("role"))

    if current_section == "projects" and any(token in title for token in ORGANIZATION_HINTS):
        return "campusExperiences"
    if current_section == "campusExperiences" and any(token.lower() in title.lower() for token in PROJECT_HINTS):
        return "projects"
    if current_section in {"internships", "workExperiences"} and any(token.lower() in title.lower() for token in PROJECT_HINTS):
        return "projects"
    if current_section == "projects" and any(token in role for token in ("部长", "主席", "负责人", "社长")) and any(
        token in title for token in ORGANIZATION_HINTS
    ):
        return "campusExperiences"
    return current_section  # type: ignore[return-value]


def review_extraction_payload(raw_payload: Dict[str, Any]) -> Dict[str, Any]:
    warnings: List[str] = []
    low_confidence_fields = _normalize_low_confidence_fields(raw_payload.get("lowConfidenceFields"))
    honors_buffer: List[str] = []

    reviewed: Dict[str, Any] = {
        "personalInfo": _normalize_personal_info(raw_payload.get("personalInfo")),
        "education": [],
        "internships": [],
        "workExperiences": [],
        "projects": [],
        "campusExperiences": [],
        "honors": [],
        "skills": [],
        "lowConfidenceFields": low_confidence_fields,
    }

    for item in raw_payload.get("education", []) if isinstance(raw_payload.get("education"), list) else []:
        normalized = _normalize_education_item(item)
        if normalized is not None:
            reviewed["education"].append(normalized)

    for section_name in ("internships", "workExperiences", "projects", "campusExperiences"):
        raw_items = raw_payload.get(section_name, [])
        if not isinstance(raw_items, list):
            continue
        for item in raw_items:
            routed_section = _route_misclassified_experience(item if isinstance(item, dict) else {}, section_name)
            normalized = _normalize_experience_item(item, kind=routed_section, warnings=warnings)
            if normalized is not None:
                reviewed[routed_section].append(normalized)

    if isinstance(raw_payload.get("experiences"), list):
        for item in raw_payload.get("experiences", []):
            if not isinstance(item, dict):
                continue
            category = _clean_text(item.get("category")).lower()
            routed_section = {
                "internship": "internships",
                "intern": "internships",
                "实习": "internships",
                "work": "workExperiences",
                "job": "workExperiences",
                "experience": "workExperiences",
                "工作": "workExperiences",
                "project": "projects",
                "项目": "projects",
                "campus": "campusExperiences",
                "校园": "campusExperiences",
            }.get(category)
            if routed_section is None:
                continue
            normalized = _normalize_experience_item(
                {
                    "company": item.get("title"),
                    "name": item.get("title"),
                    "organization": item.get("title"),
                    "role": item.get("role"),
                    "date": item.get("date") or item.get("time"),
                    "start": item.get("start"),
                    "end": item.get("end"),
                    "descriptions": item.get("highlights") or item.get("descriptions"),
                },
                kind=routed_section,
                warnings=warnings,
            )
            if normalized is not None:
                reviewed[routed_section].append(normalized)

    reviewed["skills"] = _normalize_skills(raw_payload.get("skills"), honors_buffer)
    skill_names = [item["name"] for item in reviewed["skills"]]
    reviewed["honors"] = _normalize_honors(raw_payload.get("honors"), skill_names)
    locked_user_skill_names = {
        _clean_skill_display_text(item["name"])
        for item in reviewed["skills"]
        if item.get("source") == "user_input"
        and _clean_skill_display_text(_resolve_skill_display_text(item)) != _clean_skill_display_text(item.get("name"))
    }
    promotable_skill_names = [
        name
        for name in skill_names
        if _clean_skill_display_text(name) not in locked_user_skill_names
    ]
    reviewed["skills"] = _promote_skill_names_to_items(reviewed["skills"], promotable_skill_names)
    if honors_buffer:
        reviewed["honors"] = _merge_unique_strings(reviewed["honors"], honors_buffer)

    reviewed["pendingQuestions"] = _build_pending_questions(raw_payload, low_confidence_fields)
    reviewed["warnings"] = _build_warnings(raw_payload, warnings)
    return reviewed


def _format_section_counts(candidate_updated_sections: List[str], candidate_resume: ResumeDocument, previous_candidate: ResumeDocument) -> str:
    labels = {
        "personalInfo": "基本信息",
        "education": "教育经历",
        "internships": "实习经历",
        "workExperiences": "工作经历",
        "projects": "项目经历",
        "campusExperiences": "校园经历",
        "honors": "荣誉证书",
        "skills": "技能及其他",
    }
    pieces: List[str] = []
    for section in candidate_updated_sections:
        if section == "personalInfo":
            before = previous_candidate["personalInfo"]
            after = candidate_resume["personalInfo"]
            field_count = sum(1 for key, value in after.items() if _clean_text(value) and _clean_text(value) != _clean_text(before.get(key)))
            pieces.append(f"{labels[section]} {field_count} 项")
            continue
        delta = len(candidate_resume[section]) - len(previous_candidate[section])
        count = len(candidate_resume[section])
        if delta > 0:
            pieces.append(f"{labels[section]} +{delta}")
        elif count:
            pieces.append(f"{labels[section]} {count} 条")
        else:
            pieces.append(labels[section])
    return "、".join(pieces)


def build_assistant_message(
    *,
    candidate_updated: bool,
    candidate_resume: ResumeDocument,
    previous_candidate: ResumeDocument,
    changed_sections: List[str],
    pending_questions: List[str],
    warnings: List[str],
    user_text: str,
) -> str:
    if not candidate_updated:
        if any(token in user_text for token in ("排版", "模板", "画布", "css", "布局", "html")):
            return "当前 AI 只负责提取简历信息，不负责排版或页面结构。请直接补充学校、公司、项目、时间和职责等事实。"
        return "这轮没有提取到稳定的简历字段。请直接补充学校、公司、项目名、时间区间、岗位角色或具体成果。"

    parts = [f"已识别到 {_format_section_counts(changed_sections, candidate_resume, previous_candidate)}，先放入候选更新。"]
    if pending_questions:
        parts.append(f"待确认：{pending_questions[0]}")
    elif warnings:
        parts.append(f"注意：{warnings[0]}")
    parts.append("确认后才会写入正式简历。")
    return " ".join(parts)


def build_assistant_message(
    *,
    candidate_updated: bool,
    candidate_resume: ResumeDocument,
    previous_candidate: ResumeDocument,
    changed_sections: List[str],
    pending_questions: List[str],
    warnings: List[str],
    user_text: str,
) -> str:
    if not candidate_updated:
        if any(token in user_text for token in ("排版", "模板", "画布", "css", "布局", "html")):
            return "当前 AI 只负责提取和改写简历信息，不负责排版或页面结构。你可以直接补充学校、公司、项目、时间和职责等事实。"
        return "这轮没有提取到稳定的简历字段。请直接补充学校、公司、项目名、时间区间、岗位角色或具体成果。"

    parts = [f"已识别到 {_format_section_counts(changed_sections, candidate_resume, previous_candidate)}，并已直接同步到右侧简历。"]
    if pending_questions:
        parts.append(f"还建议补充：{pending_questions[0]}")
    elif warnings:
        parts.append(f"注意：{warnings[0]}")
    return " ".join(parts)


class ResumeAgent:
    def __init__(
        self,
        llm_chat: LLMChatGenerate | None = None,
        llm_chat_stream: LLMChatStreamGenerate | None = None,
        model_timeout_seconds: float = 12.0,
        chat_max_tokens: int = 1400,
    ) -> None:
        self._llm_chat = llm_chat
        self._llm_chat_stream = llm_chat_stream
        self._model_timeout_seconds = max(3.0, float(model_timeout_seconds))
        self._chat_max_tokens = max(400, int(chat_max_tokens))

    def normalize_document(self, value: Any) -> ResumeDocument:
        return normalize_resume_document(value)

    def _build_extractor_messages(
        self,
        *,
        user_text: str,
        confirmed_resume: ResumeDocument,
        candidate_resume: ResumeDocument,
        history: List[Dict[str, str]],
        target_jd: str,
    ) -> List[Dict[str, str]]:
        target_jd_block = _clean_multiline_text(target_jd)[:2000]
        system_prompt = """
你是“简历信息提取器”，不是排版器，不是润色器，不是页面生成器。

你的唯一职责：
1. 识别用户本轮输入中的简历事实。
2. 提取结构化字段。
3. 把内容归类到正确模块。
4. 产出候选更新所需的原始结构化数据。
5. 产出 pendingQuestions、warnings、lowConfidenceFields。

严格禁止：
- 生成页面布局、白纸画布、模板、HTML、CSS、文档树。
- 改写学校名、专业名、公司名、项目名、组织名、奖项名、证书名、岗位名。
- 擅自补全一个“更好看”的名称。
- 把总结句、空泛能力词写进项目/实习/工作/校园经历。
- 编造缺失信息。

抽取规则：
- 未提供的信息填 null、空字符串或空数组。
- 不确定时放进 lowConfidenceFields 或 pendingQuestions。
- 时间区间优先保留范围，不要把开始和结束时间压缩成单个时间点。
- honors / skills / campus / project 必须分开。
- skills 只放技能或工具名；honors 只放奖项、证书、认证。

输出要求：
- 只能输出 JSON。
- 不要输出解释、寒暄、总结、Markdown、代码块。

JSON 顶层字段必须严格包含：
{
  "personalInfo": {"name": null, "jobTarget": null, "phone": null, "email": null, "city": null, "summary": null},
  "education": [{"school": null, "major": null, "degree": null, "date": null, "start": null, "end": null, "details": []}],
  "internships": [{"company": null, "role": null, "date": null, "start": null, "end": null, "descriptions": []}],
  "workExperiences": [{"company": null, "role": null, "date": null, "start": null, "end": null, "descriptions": []}],
  "projects": [{"name": null, "role": null, "date": null, "start": null, "end": null, "descriptions": []}],
  "campusExperiences": [{"organization": null, "role": null, "date": null, "start": null, "end": null, "descriptions": []}],
  "honors": [{"title": null, "issuer": null, "date": null, "start": null, "end": null}],
  "skills": [],
  "pendingQuestions": [],
  "warnings": [],
  "lowConfidenceFields": [{"section": "", "field": "", "value": "", "reason": ""}]
}
Additional rules for `skills`:
- If the user message itself is a skill sentence, write it into `skills` directly.
- Preserve the original wording in `rawText` and `displayText`.
- `displayText` should default to the user's original phrase, not a compressed label.
- Split multiple skill clauses on `;` or `；`.
- Do not rewrite `我了解大模型协同` into a shorter or more standardized phrase.
        """.strip()

        user_prompt = (
            "当前已确认简历 JSON：\n"
            f"{json.dumps(confirmed_resume, ensure_ascii=False)}\n\n"
            "当前候选简历 JSON：\n"
            f"{json.dumps(candidate_resume, ensure_ascii=False)}\n\n"
            "最近对话历史 JSON：\n"
            f"{json.dumps(history, ensure_ascii=False)}\n\n"
            f"目标 JD：\n{target_jd_block or '(empty)'}\n\n"
            "用户本轮输入：\n"
            f"{user_text}"
        )

        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

    async def _call_extractor(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        if self._llm_chat is None:
            raise RuntimeError("resume extractor model is unavailable")

        last_error: Exception | None = None
        for attempt in range(2):
            try:
                response = await asyncio.wait_for(
                    self._llm_chat(
                        messages=messages,
                        temperature=0.05,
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
        if error_detail:
            raise RuntimeError(f"resume extractor failed ({error_name}): {error_detail}")
        raise RuntimeError(f"resume extractor failed ({error_name})")

    async def _stream_extractor(self, messages: List[Dict[str, str]]) -> AsyncIterator[str]:
        if self._llm_chat_stream is None:
            raise RuntimeError("resume extractor stream is unavailable")

        last_error: Exception | None = None
        for attempt in range(2):
            try:
                async for chunk in self._llm_chat_stream(
                    messages=messages,
                    temperature=0.05,
                    max_tokens=self._chat_max_tokens,
                    response_format={"type": "json_object"} if attempt == 0 else None,
                ):
                    text = str(chunk or "")
                    if not text:
                        continue
                    yield text
                return
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt == 0 and _is_json_mode_not_supported_error(exc):
                    continue
                break

        error_name = type(last_error).__name__ if last_error else "UnknownError"
        error_detail = str(last_error).strip() if last_error else ""
        if error_detail:
            raise RuntimeError(f"resume extractor stream failed ({error_name}): {error_detail}")
        raise RuntimeError(f"resume extractor stream failed ({error_name})")

    def _build_turn_result(
        self,
        *,
        cleaned_text: str,
        normalized_confirmed: ResumeDocument,
        normalized_candidate: ResumeDocument,
        preview_resume_source: PreviewResumeSource,
        reviewed_payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        previous_candidate = normalize_resume_document(normalized_candidate)
        next_candidate = build_candidate_resume(normalized_confirmed, normalized_candidate, reviewed_payload)
        candidate_patch = build_section_replace_patch(normalized_confirmed, next_candidate)
        candidate_updated = bool(candidate_patch["operations"])
        changed_sections = [str(item.get("section", "")).strip() for item in candidate_patch["operations"] if str(item.get("section", "")).strip()]

        next_preview_source: PreviewResumeSource = "candidate" if candidate_updated else "confirmed"
        if not candidate_updated and preview_resume_source == "candidate" and _resume_has_meaningful_content(normalized_candidate):
            next_preview_source = "candidate"

        assistant_message = build_assistant_message(
            candidate_updated=candidate_updated,
            candidate_resume=next_candidate,
            previous_candidate=previous_candidate,
            changed_sections=changed_sections,
            pending_questions=reviewed_payload["pendingQuestions"],
            warnings=reviewed_payload["warnings"],
            user_text=cleaned_text,
        )

        return {
            "assistant_message": assistant_message,
            "candidate_resume": next_candidate if candidate_updated or _resume_has_meaningful_content(normalized_candidate) else None,
            "confirmed_resume": normalized_confirmed,
            "candidate_patch": candidate_patch,
            "candidate_updated": candidate_updated,
            "preview_resume_source": next_preview_source,
            "pending_questions": reviewed_payload["pendingQuestions"],
            "warnings": reviewed_payload["warnings"],
            "changed_sections": changed_sections,
            "source": "model_extractor",
            "extraction": reviewed_payload,
            "resume_json": next_candidate if candidate_updated else normalized_confirmed,
            "resume_updated": candidate_updated,
            "applied_tools": [],
            "warning": " | ".join(reviewed_payload["warnings"]) if reviewed_payload["warnings"] else None,
        }

    def _build_stream_summary_text(
        self,
        *,
        previous_candidate: ResumeDocument,
        next_candidate: ResumeDocument,
        patch: Dict[str, Any],
    ) -> List[str]:
        field_labels = {
            "name": "姓名",
            "jobTarget": "求职方向",
            "phone": "电话",
            "email": "邮箱",
            "city": "城市",
            "summary": "个人概括",
        }
        section_labels = {
            "education": "教育经历",
            "internships": "实习经历",
            "workExperiences": "工作经历",
            "projects": "项目经历",
            "campusExperiences": "校园经历",
            "honors": "荣誉证书",
            "skills": "技能模块",
        }
        snippets: List[str] = []
        for operation in patch.get("operations", []):
            if operation.get("op") != "replace":
                continue
            section = _clean_text(operation.get("section"))
            if section == "personalInfo":
                changed_fields = [
                    label
                    for field, label in field_labels.items()
                    if _clean_text(previous_candidate.get("personalInfo", {}).get(field))
                    != _clean_text(next_candidate.get("personalInfo", {}).get(field))
                    and _clean_text(next_candidate.get("personalInfo", {}).get(field))
                ]
                if changed_fields:
                    snippets.append(f"已识别到 {'、'.join(changed_fields)}。")
                continue
            label = section_labels.get(section)
            if not label:
                continue
            before_items = previous_candidate.get(section, [])
            after_items = next_candidate.get(section, [])
            if isinstance(before_items, list) and isinstance(after_items, list) and len(after_items) > len(before_items):
                snippets.append(f"已补充 {len(after_items) - len(before_items)} 条{label}。")
            else:
                snippets.append(f"已更新{label}。")
        return snippets

    def _build_patch_events(
        self,
        *,
        previous_candidate: ResumeDocument,
        next_candidate: ResumeDocument,
    ) -> List[StreamEvent]:
        patch = build_section_replace_patch(previous_candidate, next_candidate)
        events: List[StreamEvent] = []

        for operation in patch.get("operations", []):
            if operation.get("op") != "replace":
                continue
            section = _clean_text(operation.get("section"))
            if not section:
                continue

            if section == "personalInfo":
                previous_info = previous_candidate.get("personalInfo", {})
                next_info = next_candidate.get("personalInfo", {})
                if not isinstance(previous_info, dict) or not isinstance(next_info, dict):
                    continue
                for field, value in next_info.items():
                    if _safe_json_dumps(previous_info.get(field)) == _safe_json_dumps(value):
                        continue
                    events.append(
                        {
                            "type": "field_patch",
                            "payload": {
                                "module": "personalInfo",
                                "field": field,
                                "value": deepcopy(value),
                            },
                        }
                    )
                continue

            before_section = previous_candidate.get(section, [])
            after_section = next_candidate.get(section, [])
            changed_item_index: int | None = None
            if isinstance(before_section, list) and isinstance(after_section, list):
                max_len = max(len(before_section), len(after_section))
                for index in range(max_len):
                    before_item = before_section[index] if index < len(before_section) else None
                    after_item = after_section[index] if index < len(after_section) else None
                    if _safe_json_dumps(before_item) != _safe_json_dumps(after_item):
                        changed_item_index = index
                        break

            events.append(
                {
                    "type": "section_patch",
                    "payload": {
                        "module": section,
                        "value": deepcopy(after_section),
                        "itemIndex": changed_item_index,
                    },
                }
            )

        for snippet in self._build_stream_summary_text(
            previous_candidate=previous_candidate,
            next_candidate=next_candidate,
            patch=patch,
        ):
            events.append({"type": "text_delta", "payload": {"text": snippet}})

        return events

    async def stream_turn(
        self,
        *,
        user_text: str,
        confirmed_resume: ResumeDocument | None = None,
        candidate_resume: ResumeDocument | None = None,
        preview_resume_source: PreviewResumeSource = "confirmed",
        target_jd: str = "",
        history: List[Dict[str, str]] | None = None,
        draft_resume: ResumeDocument | None = None,
        resume_context: ResumeDocument | None = None,
    ) -> AsyncIterator[StreamEvent]:
        cleaned_text = _clean_multiline_text(user_text)
        if not cleaned_text:
            raise ValueError("user_text is empty")

        normalized_confirmed = normalize_resume_document(confirmed_resume or resume_context or draft_resume)
        normalized_candidate = normalize_resume_document(candidate_resume or normalized_confirmed)
        normalized_history = _compact_history(history)

        if preview_resume_source not in {"candidate", "confirmed"}:
            preview_resume_source = "confirmed"

        messages = self._build_extractor_messages(
            user_text=cleaned_text,
            confirmed_resume=normalized_confirmed,
            candidate_resume=normalized_candidate,
            history=normalized_history,
            target_jd=target_jd,
        )

        yield {
            "type": "status",
            "payload": {
                "phase": "started",
                "message": "已开始识别这轮简历信息。",
            },
        }
        yield {
            "type": "text_delta",
            "payload": {
                "text": "我正在提取这轮简历信息，并把稳定字段同步到候选预览。\n\n",
            },
        }
        yield {
            "type": "status",
            "payload": {
                "phase": "receiving",
                "message": "正在接收模型流式结果。",
            },
        }

        raw_text_parts: List[str] = []
        last_partial_signature = ""
        last_parse_length = 0
        last_stream_candidate = normalize_resume_document(normalized_candidate)

        async for chunk in self._stream_extractor(messages):
            if not chunk:
                continue
            raw_text_parts.append(chunk)
            current_raw_text = "".join(raw_text_parts)
            if len(current_raw_text) - last_parse_length < 36 and not any(marker in chunk for marker in ('}', ']', ',', ':')):
                continue
            last_parse_length = len(current_raw_text)

            partial_raw_payload = _extract_partial_json_object(current_raw_text)
            if not partial_raw_payload:
                continue
            partial_signature = _safe_json_dumps(partial_raw_payload)
            if partial_signature == last_partial_signature:
                continue
            last_partial_signature = partial_signature

            yield {
                "type": "status",
                "payload": {
                    "phase": "parsing",
                    "message": "正在解析结构化字段。",
                },
            }

            reviewed_partial = review_extraction_payload(partial_raw_payload)
            reviewed_partial = _supplement_reviewed_payload_from_user_text(
                reviewed_partial,
                cleaned_text,
                base_resume=normalized_candidate,
                history=normalized_history,
            )
            next_stream_candidate = build_candidate_resume(
                normalized_confirmed,
                normalized_candidate,
                reviewed_partial,
            )
            patch_events = self._build_patch_events(
                previous_candidate=last_stream_candidate,
                next_candidate=next_stream_candidate,
            )
            if not patch_events:
                continue

            yield {
                "type": "status",
                "payload": {
                    "phase": "patching",
                    "message": "正在同步候选简历预览。",
                },
            }
            for event in patch_events:
                yield event
            last_stream_candidate = next_stream_candidate

        final_raw_payload = _extract_json_object("".join(raw_text_parts))
        reviewed_payload = review_extraction_payload(final_raw_payload)
        reviewed_payload = _supplement_reviewed_payload_from_user_text(
            reviewed_payload,
            cleaned_text,
            base_resume=normalized_candidate,
            history=normalized_history,
        )
        result = self._build_turn_result(
            cleaned_text=cleaned_text,
            normalized_confirmed=normalized_confirmed,
            normalized_candidate=normalized_candidate,
            preview_resume_source=preview_resume_source,
            reviewed_payload=reviewed_payload,
        )

        final_candidate = normalize_resume_document(result.get("candidate_resume") or normalized_candidate)
        final_patch_events = self._build_patch_events(
            previous_candidate=last_stream_candidate,
            next_candidate=final_candidate,
        )
        if final_patch_events:
            yield {
                "type": "status",
                "payload": {
                    "phase": "patching",
                    "message": "正在汇总最终候选结果。",
                },
            }
            for event in final_patch_events:
                yield event

        yield {
            "type": "status",
            "payload": {
                "phase": "completed",
                "message": "本轮候选结果已完成汇总。",
            },
        }
        yield {
            "type": "done",
            "payload": {
                "finalText": result["assistant_message"],
                "finalCandidate": deepcopy(result.get("candidate_resume")),
                "response": deepcopy(result),
            },
        }

    async def handle_turn(
        self,
        *,
        user_text: str,
        confirmed_resume: ResumeDocument | None = None,
        candidate_resume: ResumeDocument | None = None,
        preview_resume_source: PreviewResumeSource = "confirmed",
        target_jd: str = "",
        history: List[Dict[str, str]] | None = None,
        draft_resume: ResumeDocument | None = None,
        resume_context: ResumeDocument | None = None,
    ) -> Dict[str, Any]:
        cleaned_text = _clean_multiline_text(user_text)
        if not cleaned_text:
            raise ValueError("user_text is empty")

        normalized_confirmed = normalize_resume_document(confirmed_resume or resume_context or draft_resume)
        normalized_candidate = normalize_resume_document(candidate_resume or normalized_confirmed)
        normalized_history = _compact_history(history)

        if preview_resume_source not in {"candidate", "confirmed"}:
            preview_resume_source = "confirmed"

        raw_payload = await self._call_extractor(
            self._build_extractor_messages(
                user_text=cleaned_text,
                confirmed_resume=normalized_confirmed,
                candidate_resume=normalized_candidate,
                history=normalized_history,
                target_jd=target_jd,
            )
        )
        reviewed_payload = review_extraction_payload(raw_payload)
        reviewed_payload = _supplement_reviewed_payload_from_user_text(
            reviewed_payload,
            cleaned_text,
            base_resume=normalized_candidate,
            history=normalized_history,
        )
        return self._build_turn_result(
            cleaned_text=cleaned_text,
            normalized_confirmed=normalized_confirmed,
            normalized_candidate=normalized_candidate,
            preview_resume_source=preview_resume_source,
            reviewed_payload=reviewed_payload,
        )


def _extract_project_title_from_text(text: str) -> str:
    text = _clean_multiline_text(text)
    if not text:
        return ""

    patterns = (
        r"(?:\u9879\u76ee\u7ecf\u5386|\u9879\u76ee)(?:\u53eb\u505a|\u53eb)\s*([^\n\uff0c\u3002\uff1b;]{2,40})",
        r"(?:\u9879\u76ee(?:\u540d\u79f0|\u540d)?\s*(?:\u53eb\u505a|\u53eb|\u540d\u79f0(?:\u662f|\u4e3a)|\u4e3a)|\u9879\u76ee\u540d\u79f0(?:\u662f|\u4e3a))\s*([^\n\uff0c\u3002\uff1b;]{2,40})",
        r"(?:\u53c2\u52a0\u4e86|\u53c2\u52a0\u8fc7|\u53c2\u4e0e\u4e86|\u53c2\u4e0e\u8fc7|\u505a\u8fc7|\u8d1f\u8d23\u8fc7)\s*([^\n\uff0c\u3002\uff1b;]{2,40}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
        r"\u5728\s*([^\n\uff0c\u3002\uff1b;]{2,20}?)\s*(?:\u8fdb\u884c|\u5f00\u5c55|\u53c2\u4e0e|\u53c2\u52a0)\s*([^\n\uff0c\u3002\uff1b;]{2,24}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
        r"(?:\u5f00\u53d1\u4e86|\u5b9e\u73b0\u4e86|\u8bbe\u8ba1\u4e86)\s*([^\n\uff0c\u3002\uff1b;]{2,40}?(?:\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u9879\u76ee))",
        r"([^\n\uff0c\u3002\uff1b;]{2,40}?(?:\u62a4\u7f51\u884c\u52a8|\u9879\u76ee|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3|\u5f00\u53d1|\u6d4b\u8bd5|\u5efa\u8bbe))",
    )
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        candidate = match.group(1) if not match.lastindex or match.lastindex == 1 else f"{match.group(1)}{match.group(2)}"
        candidate = _normalize_project_title_candidate(candidate)
        if candidate:
            return candidate
    return _infer_project_title_from_text_fallback(text)


def _extract_obvious_project_item_from_text(user_text: str) -> Dict[str, Any] | None:
    text = _clean_multiline_text(user_text)
    if not text:
        return None
    if "\u9879\u76ee" not in text and not re.search(r"(?:\u62a4\u7f51\u884c\u52a8|\u7cfb\u7edf|\u5e73\u53f0|\u7f51\u7ad9|\u5c0f\u7a0b\u5e8f|\u6f14\u7ec3)", text):
        return None

    name = _extract_project_title_from_text(text)
    role = _extract_project_role_from_text(text)
    date = _extract_project_date_from_text(text)

    if not name and not role and not date:
        return None
    return {
        "name": name,
        "role": role,
        "date": date,
        "descriptions": [],
    }


__all__ = [
    "ResumeAgent",
    "build_candidate_resume",
    "build_section_replace_patch",
    "create_empty_resume_document",
    "normalize_resume_document",
    "review_extraction_payload",
]
