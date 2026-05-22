from __future__ import annotations

import hashlib
import json
import logging
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List

from interview_system.backend.retrieval.loader import InterviewDataLoader, InterviewQuestionRecord
from interview_system.backend.retrieval.search import (
    InterviewRetriever as InterviewSystemRetriever,
    QueryEmbedder,
    SearchFilters,
)


RAG_ROLE_PROFILES: Dict[str, Dict[str, Any]] = {
    "java_backend": {
        "label": "Java 后端",
        "prompt": "你正在进行 Java 后端岗位模拟面试。优先从 Java 基础、并发与 JVM、数据库与缓存、Spring/分布式和项目实践组织问题。",
        "focus": ["Java 基础", "并发/JVM", "MySQL/Redis", "Spring/分布式", "项目实战"],
    },
    "cpp": {
        "label": "C++",
        "prompt": "C++ interview focus: syntax, OOP, STL, memory management, concurrency, Linux, and network services.",
        "focus": ["C++ basics", "STL/templates", "memory", "concurrency", "Linux/network"],
    },
    "php": {
        "label": "PHP",
        "prompt": "PHP interview focus: language basics, frameworks, MySQL, Redis, API design, performance, and security.",
        "focus": ["PHP basics", "frameworks", "MySQL/Redis", "API design", "performance/security"],
    },
    "python_backend": {
        "label": "Python 后端",
        "prompt": "你正在进行 Python 后端岗位模拟面试。优先从 Python 语言特性、并发模型、Web 框架、工程化和后端项目实践组织问题。",
        "focus": ["Python 基础", "并发模型", "Django/FastAPI", "工程化", "项目实战"],
    },
    "data_engineer": {
        "label": "数据库",
        "prompt": "你正在进行数据库岗位模拟面试。优先从 SQL 基础、索引与执行计划、事务与锁、MySQL 架构和性能优化组织问题。",
        "focus": ["SQL", "索引/执行计划", "事务/锁", "MySQL 架构", "性能优化"],
    },
    "web_frontend": {
        "label": "Web 前端",
        "prompt": "你正在进行 Web 前端岗位模拟面试。优先从 JavaScript/TypeScript、浏览器原理、Vue/React、工程化和性能优化组织问题。",
        "focus": ["JavaScript", "浏览器原理", "Vue/React", "工程化", "性能优化"],
    },
    "cybersec": {
        "label": "网络安全",
        "prompt": "你正在进行网络安全岗位模拟面试。优先从 Web 安全、网络安全、攻防基础、漏洞分析和应急响应组织问题。",
        "focus": ["Web 安全", "网络安全", "攻防基础", "漏洞分析", "应急响应"],
    },
    "llm_algorithm": {
        "label": "大模型算法",
        "prompt": "你正在进行大模型算法岗位模拟面试。优先从 Transformer、预训练与微调、对齐训练、RAG/Agent 和推理优化组织问题。",
        "focus": ["Transformer", "预训练/微调", "对齐训练", "RAG/Agent", "推理优化"],
    },
    "devops": {
        "label": "DevOps",
        "prompt": "你正在进行 DevOps 岗位模拟面试。优先从 Linux、CI/CD、容器化、云原生、监控与高可用组织问题。",
        "focus": ["Linux", "CI/CD", "Docker/Kubernetes", "云原生", "监控/高可用"],
    },
}

ROLE_ALIASES: Dict[str, str] = {
    "backend": "java_backend",
    "java": "java_backend",
    "java backend": "java_backend",
    "java-backend": "java_backend",
    "java后端": "java_backend",
    "java 后端": "java_backend",
    "spring": "java_backend",
    "cpp": "cpp",
    "c++": "cpp",
    "c/c++": "cpp",
    "c plus plus": "cpp",
    "php": "php",
    "php backend": "php",
    "php-backend": "php",
    "php ???": "php",
    "python": "python_backend",
    "python backend": "python_backend",
    "python-backend": "python_backend",
    "python后端": "python_backend",
    "python 后端": "python_backend",
    "python开发": "python_backend",
    "python 开发": "python_backend",
    "frontend": "web_frontend",
    "web": "web_frontend",
    "web frontend": "web_frontend",
    "web front-end": "web_frontend",
    "前端": "web_frontend",
    "前端开发": "web_frontend",
    "database": "data_engineer",
    "dba": "data_engineer",
    "data_development": "data_engineer",
    "data_engineering": "data_engineer",
    "data engineer": "data_engineer",
    "data-engineer": "data_engineer",
    "big_data_development": "data_engineer",
    "big data": "data_engineer",
    "大数据": "data_engineer",
    "大数据开发": "data_engineer",
    "数据库": "data_engineer",
    "cyber_security": "cybersec",
    "cybersecurity": "cybersec",
    "cyber security": "cybersec",
    "network security": "cybersec",
    "security": "cybersec",
    "网络安全": "cybersec",
    "llm": "llm_algorithm",
    "large_model": "llm_algorithm",
    "ai_algorithm": "llm_algorithm",
    "大模型算法": "llm_algorithm",
    "ops": "devops",
    "dev ops": "devops",
    "devops": "devops",
    "运维": "devops",
    "运维开发": "devops",
}

ROLE_DOMAIN_HINTS: Dict[str, tuple[str, ...]] = {
    "java_backend": ("java", "jvm", "spring", "redis", "mysql", "并发", "线程", "事务", "缓存", "mq", "微服务"),
    "cpp": ("c++", "cpp", "stl", "template", "memory", "pointer", "thread", "linux", "socket", "epoll", "?", "??"),
    "php": ("php", "composer", "laravel", "thinkphp", "mysql", "redis", "session", "??", "??", "??", "??"),
    "python_backend": ("python", "django", "flask", "fastapi", "celery", "gunicorn", "asyncio", "gil", "协程", "装饰器"),
    "data_engineer": ("sql", "mysql", "索引", "事务", "锁", "执行计划", "数据库", "范式", "存储引擎", "主从"),
    "web_frontend": ("javascript", "typescript", "vue", "react", "浏览器", "事件循环", "promise", "css", "html", "性能"),
    "cybersec": ("security", "xss", "csrf", "sql", "rce", "ddos", "渗透", "安全", "漏洞", "攻防", "应急"),
    "llm_algorithm": ("transformer", "llm", "大模型", "attention", "sft", "rlhf", "rag", "agent", "推理", "量化"),
    "devops": ("linux", "docker", "kubernetes", "k8s", "jenkins", "ci/cd", "nginx", "terraform", "ansible", "prometheus"),
}

ROLE_NEIGHBOR_WEIGHTS: Dict[str, Dict[str, float]] = {
    "java_backend": {"python_backend": 0.35, "data_engineer": 0.35, "devops": 0.2},
    "cpp": {"java_backend": 0.2, "devops": 0.2},
    "php": {"java_backend": 0.25, "data_engineer": 0.15, "devops": 0.1},
    "python_backend": {"java_backend": 0.35, "llm_algorithm": 0.4, "devops": 0.2},
    "data_engineer": {"java_backend": 0.3, "python_backend": 0.15, "devops": 0.2},
    "web_frontend": {"devops": 0.1},
    "cybersec": {"devops": 0.15},
    "llm_algorithm": {"python_backend": 0.4, "data_engineer": 0.15, "devops": 0.1},
    "devops": {"java_backend": 0.2, "python_backend": 0.2, "data_engineer": 0.2, "cybersec": 0.15},
}

ROLE_COLLECTIONS: Dict[str, str] = {
    "java_backend": "java_interviews",
    "cpp": "cpp_interviews",
    "php": "php_interviews",
    "python_backend": "python_interviews",
    "data_engineer": "database_interviews",
    "web_frontend": "frontend_interviews",
    "cybersec": "cybersec_interviews",
    "llm_algorithm": "llm_algorithm_interviews",
    "devops": "devops_interviews",
}

INTERVIEW_SYSTEM_RUNTIME_ROLES: Dict[str, str] = {
    "java": "java_backend",
    "cpp": "cpp",
    "php": "php",
}

COLLECTION_TO_INTERVIEW_SYSTEM_ROLE: Dict[str, str] = {
    "java_interviews": "java",
    "cpp_interviews": "cpp",
    "php_interviews": "php",
}

DEFAULT_VECTOR_SEARCH_LIMIT = 12
MAX_VECTOR_QUERY_CHARS = 2000

WEB_FRONTEND_HINTS = (
    "vue",
    "react",
    "javascript",
    "typescript",
    "js",
    "ts",
    "html",
    "css",
    "dom",
    "bom",
    "node",
    "vite",
    "webpack",
    "浏览器",
    "前端",
    "小程序",
    "组件化",
)
def _load_jsonl(path: Path) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            if isinstance(payload, dict):
                records.append(payload)
    return records


def _load_json_array(path: Path) -> List[Dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    if isinstance(payload, list):
        return [entry for entry in payload if isinstance(entry, dict)]
    return []


def _normalize_role_name(role: str) -> str:
    normalized = str(role).strip()
    if not normalized:
        return "java_backend"

    compact = re.sub(r"[-\s]+", "_", normalized.lower())
    alias = (
        ROLE_ALIASES.get(normalized)
        or ROLE_ALIASES.get(normalized.lower())
        or ROLE_ALIASES.get(compact)
    )
    return alias or normalized


def _dedupe_strings(values: Iterable[str], limit: int | None = None) -> List[str]:
    results: List[str] = []
    seen = set()
    for value in values:
        cleaned = str(value).strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        results.append(cleaned)
        if limit is not None and len(results) >= limit:
            break
    return results


def _string_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return _dedupe_strings(str(item).strip() for item in value if str(item).strip())
    if value is None:
        return []
    text = str(value).strip()
    return [text] if text else []


def _topic_keywords(*values: Any, limit: int = 8) -> List[str]:
    candidates: List[str] = []
    for value in values:
        if isinstance(value, list):
            candidates.extend(str(item).strip() for item in value if str(item).strip())
            continue
        if value is None:
            continue
        text = str(value).strip()
        if not text:
            continue
        candidates.extend(re.split(r"[\s，,。；;、/|（）()：:【】\[\]·]+", text))
        candidates.extend(re.findall(r"[a-zA-Z][a-zA-Z0-9_+#.-]*", text))

    filtered = [
        token.strip()
        for token in candidates
        if token
        and 1 < len(token.strip()) <= 28
        and token.strip() not in {"问题", "什么", "为什么", "如何", "介绍", "请介绍", "请解释"}
    ]
    return _dedupe_strings(filtered, limit=limit)


def _summary_points(text: str, limit: int = 4) -> List[str]:
    if not text:
        return []

    parts: List[str] = []
    for chunk in re.split(r"[。；;！？\n]", text):
        cleaned = re.sub(r"^[0-9一二三四五六七八九十①②③④⑤⑥⑦⑧⑨⑩]+[.、:：)\s-]*", "", chunk.strip())
        if not cleaned:
            continue
        shortened = re.split(r"[，,、:：/]", cleaned)[0].strip()
        if 2 <= len(shortened) <= 24:
            parts.append(shortened)
        elif len(cleaned) <= 24:
            parts.append(cleaned)
        if len(parts) >= limit:
            break
    return _dedupe_strings(parts, limit=limit)


def _make_item_id(prefix: str, *parts: Any) -> str:
    seed = "::".join(str(part).strip() for part in parts if str(part).strip())
    digest = hashlib.sha1(seed.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{digest}"


def _record_entries(record: Dict[str, Any]) -> List[Dict[str, Any]]:
    data = record.get("data")
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return [entry for entry in data if isinstance(entry, dict)]
    return []


def _classify_battle_role(*texts: str) -> str:
    joined = " ".join(texts).lower()
    if any(hint in joined for hint in WEB_FRONTEND_HINTS):
        return "web_frontend"
    return "java_backend"


def _build_standard_items(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    item_by_node_name: Dict[str, str] = {}
    pending_relations: List[tuple[Dict[str, Any], List[str]]] = []

    for record in records:
        source_seed = record.get("chunk_sha1") or record.get("source_file") or ""
        for entry_index, data in enumerate(_record_entries(record)):
            question = str(data.get("question", "")).strip()
            if not question:
                continue

            node_name = str(data.get("node_name", "")).strip() or question
            category = str(data.get("category", "")).strip() or "technical"
            excellent_answer = str(data.get("standard_answer", "")).strip()
            related_names = _string_list(data.get("related_nodes"))
            item_id = _make_item_id("std", source_seed, entry_index, node_name, question)
            item_by_node_name.setdefault(node_name, item_id)

            keywords = _topic_keywords(node_name, category, related_names, question, limit=8)
            expected_points = _summary_points(excellent_answer, limit=4) or keywords[:4]
            followups = [f"你再展开说说 {name} 的原理、适用场景和取舍。" for name in related_names[:3]]

            item = {
                "id": item_id,
                "role": "java_backend",
                "category": category,
                "difficulty": "medium",
                "question": question,
                "keywords": keywords,
                "expected_points": expected_points,
                "excellent_answer": excellent_answer,
                "followups": followups,
                "related_nodes": [],
                "tags": _topic_keywords(category, node_name, limit=6),
            }
            items.append(item)
            pending_relations.append((item, related_names))

    for item, related_names in pending_relations:
        item["related_nodes"] = [
            related_id
            for name in related_names
            for related_id in [item_by_node_name.get(name, "")]
            if related_id and related_id != item["id"]
        ][:6]

    return items


def _build_battle_items(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []

    for record in records:
        data = record.get("data")
        if not isinstance(data, dict):
            continue

        scenario = str(data.get("scenario_context", "")).strip()
        initial_question = str(data.get("initial_question", "")).strip()
        follow_up_path = [entry for entry in data.get("follow_up_path", []) if isinstance(entry, dict)]
        if not initial_question:
            continue

        role = _classify_battle_role(
            scenario,
            initial_question,
            " ".join(str(entry.get("question", "")) for entry in follow_up_path),
        )
        source_seed = record.get("chunk_sha1") or record.get("source_file") or initial_question
        raw_nodes = [{"step": 0, "question": initial_question, "intent": scenario}]
        raw_nodes.extend(
            {
                "step": int(entry.get("step", index + 1)),
                "question": str(entry.get("question", "")).strip(),
                "intent": str(entry.get("intent", "")).strip(),
            }
            for index, entry in enumerate(follow_up_path)
            if str(entry.get("question", "")).strip()
        )

        item_ids = [_make_item_id("battle", source_seed, node["step"], node["question"]) for node in raw_nodes]

        for index, node in enumerate(raw_nodes):
            future_questions = [next_node["question"] for next_node in raw_nodes[index + 1 : index + 4]]
            keywords = _topic_keywords(scenario, node["question"], node["intent"], limit=8)
            expected_points = _summary_points(node["intent"], limit=4) or keywords[:4]
            related_nodes = []
            if index > 0:
                related_nodes.append(item_ids[index - 1])
            if index + 1 < len(item_ids):
                related_nodes.append(item_ids[index + 1])

            items.append(
                {
                    "id": item_ids[index],
                    "role": role,
                    "category": "battle_followup" if index > 0 else "battle_opening",
                    "difficulty": "hard" if index > 0 else "medium",
                    "question": node["question"],
                    "keywords": keywords,
                    "expected_points": expected_points,
                    "excellent_answer": node["intent"] if index > 0 else scenario,
                    "followups": future_questions,
                    "related_nodes": related_nodes,
                    "tags": _topic_keywords(scenario, limit=6),
                }
            )

    return items


def _clean_chunk_excerpt(text: str, limit: int = 420) -> str:
    cleaned = str(text).replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"```[\s\S]*?```", " ", cleaned)
    cleaned = re.sub(r"~~~[\s\S]*?~~~", " ", cleaned)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
    cleaned = re.sub(r"^\s{0,3}#{1,6}\s*", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"^\s*[-*+]\s+", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"\n{2,}", "\n", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:limit].strip()


def _extract_heading_candidates(document: str) -> List[str]:
    headings: List[str] = []
    for line in str(document).splitlines():
        stripped = line.strip()
        if not stripped.startswith("#"):
            continue
        heading = re.sub(r"^#+\s*", "", stripped).strip()
        heading = re.sub(r"^\d+(?:\.\d+)*\s*", "", heading).strip()
        heading = re.sub(r"^[（(【[]?[一二三四五六七八九十0-9]+[）)】.、]\s*", "", heading).strip()
        if heading:
            headings.append(heading)
    return _dedupe_strings(headings, limit=6)


def _humanize_source_name(source: str) -> str:
    stem = Path(str(source)).stem
    stem = re.sub(r"_[0-9a-f]{8,}$", "", stem)
    stem = re.sub(r"^(github|community|juejin|csdn|zhihu|site)_", "", stem, flags=re.IGNORECASE)
    stem = stem.replace("_", " ").replace("-", " ")
    stem = re.sub(r"\s+", " ", stem).strip()
    return stem[:48].strip()


def _sanitize_question_text(text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", str(text))
    cleaned = cleaned.replace("⭐️", " ").replace("✨", " ").replace("★", " ")
    cleaned = cleaned.replace("**", " ")
    cleaned = re.sub(r"^[#>*\-\s]+", "", cleaned)
    cleaned = re.sub(r"^[A-Za-z0-9.+-]+(?:_[A-Za-z0-9.+-]+)+_?", "", cleaned)
    cleaned = re.sub(r"^[A-Za-z0-9_.-]{8,}\s+", "", cleaned)
    cleaned = re.sub(r"^(面试官|追问)[:：]\s*", "", cleaned)
    cleaned = re.sub(r"^\d+(?:\.\d+)*[.、)\s]+", "", cleaned)
    cleaned = re.sub(r"^(前言|背景|概述|总结|目录|开篇)\s+", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ：:;-.")
    anchor = re.search(r"((?:\d+(?:\.\d+)*[.、)\s]*)?(?:什么|为何|为什么|如何|怎么|谈谈|说说|介绍下|介绍一下|解释下|解释一下|是否|有哪些|区别|原理))", cleaned)
    if anchor and anchor.start() > 0:
        cleaned = cleaned[anchor.start():].strip()
    return cleaned


def _format_question_from_topic(topic: str, fallback_role: str) -> str:
    cleaned = _sanitize_question_text(topic)
    if not cleaned:
        if fallback_role == "web_frontend":
            return "请你说说一个前端高频考点的原理和实践。"
        return "请你说说一个后端高频考点的原理和实践。"

    if cleaned.endswith(("？", "?")):
        return cleaned
    if re.search(r"(什么|为何|为什么|如何|怎么|区别|原理|场景|流程|优化|设计|实现|失效|一致性)", cleaned):
        return f"{cleaned}？"
    if len(cleaned) <= 28:
        return f"请你讲一下 {cleaned}。"
    return cleaned[:60].rstrip("，,；;：: ") + "。"


def _derive_chunk_question(document: str, source: str, category: str) -> str:
    normalized_role = _normalize_role_name(category)
    cleaned_excerpt = _clean_chunk_excerpt(document, limit=220)
    headings = _extract_heading_candidates(document)
    generic_topics = {"背景", "介绍", "概述", "总结", "前言", "开篇", "目录", "案例", "实践", "项目"}

    question_match = re.search(r"([^。！？\n]{8,72}[？?])", cleaned_excerpt)
    if question_match:
        return _format_question_from_topic(question_match.group(1).strip(), normalized_role)

    for heading in headings[1:] + headings[:1]:
        if heading in generic_topics:
            continue
        if 3 <= len(heading) <= 52:
            return _format_question_from_topic(heading, normalized_role)

    source_topic = _humanize_source_name(source)
    if source_topic:
        return _format_question_from_topic(source_topic, normalized_role)
    return _format_question_from_topic("", normalized_role)


def _role_category_weight(requested_role: str, item: Dict[str, Any]) -> float:
    raw_role = str(requested_role).strip()
    normalized_role = _normalize_role_name(raw_role)
    item_category = str(item.get("category", "")).strip()
    item_role = _normalize_role_name(str(item.get("role", "")).strip())

    if item_role == normalized_role:
        return 1.0
    if item_category == raw_role or item_category == normalized_role:
        return 0.85
    return ROLE_NEIGHBOR_WEIGHTS.get(normalized_role, {}).get(item_role, 0.0)


def _question_quality_score(item: Dict[str, Any]) -> float:
    question = _sanitize_question_text(item.get("question", ""))
    excerpt = str(item.get("excellent_answer", "")).strip()
    score = 0.0
    has_explicit_question = bool(re.search(r"(？|\?|什么|为何|为什么|如何|怎么|谈谈|说说|介绍下|介绍一下|解释下|解释一下|是否|有哪些|区别|原理)", question))

    if 8 <= len(question) <= 48:
        score += 2.5
    elif len(question) <= 72:
        score += 1.0
    else:
        score -= 1.5

    if question.endswith(("？", "?", "。")):
        score += 0.5
    if re.search(r"[<>{}\[\]|]", question):
        score -= 4.0
    if re.search(r"(SourceType|CapturedAtUTC|SearchKeyword|title:|description:|<br/>)", question, re.IGNORECASE):
        score -= 4.0
    if re.search(r"^(请你讲一下\s*)?[A-Za-z0-9 ._-]{18,}[。.]?$", question):
        score -= 2.5
    if re.search(r"(背景|介绍|概述|总结|目录|经验|解析：第|第\s*\d+\s*题)", question):
        score -= 1.8
    if re.search(r"(第一阶段|第二阶段|第三阶段|第[一二三四五六七八九十]+阶段|学习路线|学习计划|路线图|约\s*\d+.*周)", question):
        score -= 3.2
    if "：" in question and not has_explicit_question:
        score -= 1.2
    if not has_explicit_question:
        score -= 0.8
    if excerpt.count("？") >= 1:
        score += 1.0
    if re.search(r"(Redis|MySQL|JVM|Java|Spring|线程|并发|索引|事务|缓存|Vue|React|Promise|CSS|浏览器|事件循环)", question, re.IGNORECASE):
        score += 1.2

    return score


def _role_domain_score(requested_role: str, item: Dict[str, Any]) -> float:
    hints = ROLE_DOMAIN_HINTS.get(str(requested_role).strip(), ())
    if not hints:
        return 0.0

    bag = " ".join(
        [
            _sanitize_question_text(item.get("question", "")),
            str(item.get("excellent_answer", "")),
            str(item.get("source", "")),
            str(item.get("category", "")),
            " ".join(item.get("keywords", [])),
        ]
    ).lower()
    hits = sum(1 for hint in hints if hint.lower() in bag)
    return min(2.0, hits * 0.35)


def _is_opening_candidate(item: Dict[str, Any]) -> bool:
    question = _sanitize_question_text(item.get("question", ""))
    if len(question) < 8 or len(question) > 72:
        return False
    if _question_quality_score(item) < 1.5:
        return False
    if re.search(r"(发私信|取消|发送|包了|公司就是这样|点击|上一篇|下一篇)", question):
        return False
    return True


def _role_from_collection_name(collection_name: str) -> str | None:
    cleaned = str(collection_name).strip()
    role = {value: key for key, value in ROLE_COLLECTIONS.items()}.get(cleaned)
    if role:
        return role
    if cleaned.endswith("_interviews"):
        return _normalize_role_name(cleaned[: -len("_interviews")])
    normalized = _normalize_role_name(cleaned)
    return normalized if normalized in RAG_ROLE_PROFILES else None


def _runtime_role_from_interview_system(role: str) -> str:
    normalized_role = str(role or "").strip().lower()
    return INTERVIEW_SYSTEM_RUNTIME_ROLES.get(normalized_role, normalized_role)


def _knowledge_category_from_record(record: InterviewQuestionRecord) -> str:
    normalized_type = str(record.type or "").strip().lower()
    if normalized_type == "scenario":
        return "battle_opening"
    if normalized_type == "behavioral":
        return "behavioral"
    return str(record.topic or "technical").strip() or "technical"


def _build_interview_system_payload(project_dir: Path) -> Dict[str, Any]:
    cleaned_root = project_dir / "interview_system" / "knowledge_base" / "cleaned_json"
    embeddings_root = project_dir / "interview_system" / "knowledge_base" / "embeddings"
    if not cleaned_root.exists():
        return {}

    dataset = InterviewDataLoader(cleaned_root=cleaned_root, embeddings_root=embeddings_root).load()
    if not dataset.records:
        return {}

    items: List[Dict[str, Any]] = []
    loaded_roles: set[str] = set()
    topic_buckets: Dict[tuple[str, str], List[str]] = defaultdict(list)

    for record in dataset.records:
        runtime_role = _runtime_role_from_interview_system(record.role)
        if runtime_role not in RAG_ROLE_PROFILES:
            continue

        question = str(record.question or "").strip()
        excellent_answer = str(record.answer or "").strip()
        if not question or not excellent_answer:
            continue

        tags = _dedupe_strings(
            [*list(record.tags or []), record.topic, record.type, record.difficulty],
            limit=10,
        )
        keywords = _topic_keywords(question, record.topic, record.key_points, tags, excellent_answer, limit=10)
        expected_points = _string_list(record.key_points) or _summary_points(excellent_answer, limit=4) or keywords[:4]
        followups = _string_list(record.follow_ups)
        item = {
            "id": record.id,
            "role": runtime_role,
            "category": _knowledge_category_from_record(record),
            "difficulty": str(record.difficulty or "medium").strip().lower() or "medium",
            "question": question,
            "keywords": keywords,
            "expected_points": expected_points,
            "excellent_answer": excellent_answer,
            "followups": followups,
            "related_nodes": [],
            "tags": tags or keywords[:6],
            "source": record.original_json_path or record.original_md_path or "interview_system",
        }
        items.append(item)
        loaded_roles.add(runtime_role)
        topic_buckets[(runtime_role, str(record.topic or "general").strip().lower())].append(record.id)

    if not items:
        return {}

    item_by_id = {item["id"]: item for item in items}
    for bucket in topic_buckets.values():
        for index, item_id in enumerate(bucket):
            related: List[str] = []
            if index > 0:
                related.append(bucket[index - 1])
            if index + 1 < len(bucket):
                related.append(bucket[index + 1])
            item_by_id[item_id]["related_nodes"] = related

    builtin_payload = _build_builtin_payload()
    items.extend(item for item in builtin_payload["items"] if item.get("role") not in loaded_roles)

    payload = {
        "role_profiles": RAG_ROLE_PROFILES,
        "items": items,
        "metadata": {
            "source": "interview_system",
            "path": str(cleaned_root),
        },
    }
    logging.info("Loaded %d interview items from interview_system knowledge base.", len(items))
    return payload


class InterviewSystemVectorRetrieverAdapter:
    def __init__(self, project_dir: Path) -> None:
        cleaned_root = project_dir / "interview_system" / "knowledge_base" / "cleaned_json"
        embeddings_root = project_dir / "interview_system" / "knowledge_base" / "embeddings"
        dataset = InterviewDataLoader(cleaned_root=cleaned_root, embeddings_root=embeddings_root).load()
        if not dataset.records:
            raise RuntimeError("interview_system knowledge base is empty")

        embedder = QueryEmbedder()
        if not embedder.available:
            raise RuntimeError("query embedding client is not configured")

        self._retriever = InterviewSystemRetriever(dataset, embedder=embedder)

    def search(
        self,
        query: str,
        collection_name: str = "java_interviews",
        top_k: int = 3,
        tag_filter: str | None = None,
    ) -> list[Dict[str, Any]]:
        interview_role = COLLECTION_TO_INTERVIEW_SYSTEM_ROLE.get(str(collection_name or "").strip())
        if not interview_role:
            return []

        filters = SearchFilters.from_raw(role=interview_role)
        normalized_tag = str(tag_filter or "").strip().lower()
        results = self._retriever.vector_search(query=query, filters=filters, top_k=max(1, int(top_k)))

        hits: List[Dict[str, Any]] = []
        for result in results:
            record = result.record
            searchable_tags = {record.topic.lower(), *[str(tag).lower() for tag in record.tags]}
            if normalized_tag and normalized_tag not in searchable_tags:
                continue
            hits.append(
                {
                    "id": record.id,
                    "collection_name": collection_name,
                    "question": record.question,
                    "answer": record.answer,
                    "distance": max(0.0, 1.0 - float(result.vector_score)),
                    "tags": list(record.tags),
                    "topic": record.topic,
                }
            )
        return hits


def _builtin_item(

    item_id: str,
    role: str,
    category: str,
    question: str,
    keywords: list[str],
    expected_points: list[str],
    excellent_answer: str,
    followups: list[str],
    related_nodes: list[str],
) -> Dict[str, Any]:
    return {
        "id": item_id,
        "role": role,
        "category": category,
        "difficulty": "medium",
        "question": question,
        "keywords": keywords,
        "expected_points": expected_points,
        "excellent_answer": excellent_answer,
        "followups": followups,
        "related_nodes": related_nodes,
        "tags": _dedupe_strings(keywords[:6]),
    }


def _build_builtin_payload() -> Dict[str, Any]:
    data_engineer_items = [
        _builtin_item(
            "builtin_hashmap_vs_concurrenthashmap",
            "java_backend",
            "java_core",
            "请你讲一下 HashMap 和 ConcurrentHashMap 的核心差异。",
            ["HashMap", "ConcurrentHashMap", "并发", "线程安全"],
            ["线程安全", "锁粒度", "并发读写", "扩容机制"],
            "HashMap 非线程安全，ConcurrentHashMap 通过更细粒度同步与 CAS 支持并发访问。",
            ["JDK 1.8 的 ConcurrentHashMap 为什么不再用 Segment？"],
            ["builtin_jvm_gc", "builtin_mysql_index"],
        ),
        _builtin_item(
            "builtin_jvm_gc",
            "java_backend",
            "jvm",
            "你说说 JVM 垃圾回收的基本流程，以及常见 GC 的区别。",
            ["JVM", "GC", "垃圾回收", "CMS", "G1"],
            ["分代回收", "年轻代老年代", "停顿时间", "收集器差异"],
            "JVM 通常按分代回收，不同收集器在吞吐量和停顿时间上有不同取舍。",
            ["G1 为什么适合大堆场景？"],
            ["builtin_hashmap_vs_concurrenthashmap", "builtin_spring_transaction"],
        ),
        _builtin_item(
            "builtin_mysql_index",
            "java_backend",
            "database",
            "MySQL 索引为什么能加速查询？你再讲讲回表和覆盖索引。",
            ["MySQL", "索引", "B+Tree", "回表", "覆盖索引"],
            ["B+Tree", "有序性", "回表", "覆盖索引"],
            "索引利用 B+Tree 缩小扫描范围，覆盖索引可减少回表开销。",
            ["最左前缀原则在联合索引里怎么体现？"],
            ["builtin_redis_consistency", "builtin_hashmap_vs_concurrenthashmap"],
        ),
        _builtin_item(
            "builtin_redis_consistency",
            "java_backend",
            "cache",
            "Redis 和 MySQL 一起用时，缓存一致性你一般怎么处理？",
            ["Redis", "MySQL", "缓存一致性", "双删", "延迟双删"],
            ["先更新数据库", "删除缓存", "并发一致性", "补偿机制"],
            "常见做法是以数据库为准，更新数据库后删除缓存，并结合重试或消息队列做补偿。",
            ["缓存击穿和缓存穿透你怎么防？"],
            ["builtin_mysql_index", "builtin_distributed_lock"],
        ),
        _builtin_item(
            "builtin_spring_transaction",
            "java_backend",
            "spring",
            "Spring 事务什么时候会失效？你遇到过哪些坑？",
            ["Spring", "事务", "AOP", "自调用", "传播行为"],
            ["代理机制", "自调用失效", "异常回滚", "传播行为"],
            "Spring 事务基于代理实现，自调用、异常处理不当和传播行为配置错误都可能导致失效。",
            ["事务和消息最终一致性怎么配合？"],
            ["builtin_jvm_gc", "builtin_distributed_lock"],
        ),
        _builtin_item(
            "builtin_distributed_lock",
            "java_backend",
            "distributed",
            "分布式锁你怎么设计？Redis 锁有哪些典型风险？",
            ["分布式锁", "Redis", "Redisson", "锁续期", "超时"],
            ["原子加锁", "过期时间", "误删", "续期"],
            "Redis 分布式锁需要保证加锁原子性、过期时间合理，并处理锁误删和续期问题。",
            ["Redisson 的看门狗机制解决了什么问题？"],
            ["builtin_redis_consistency", "builtin_spring_transaction"],
        ),
    ]

    web_frontend_items = [
        _builtin_item(
            "builtin_event_loop",
            "web_frontend",
            "browser",
            "请你讲一下事件循环，以及微任务和宏任务的执行顺序。",
            ["事件循环", "微任务", "宏任务", "Promise", "setTimeout"],
            ["事件循环", "微任务优先", "宏任务队列", "渲染时机"],
            "事件循环会在每轮宏任务后清空微任务队列，再进入下一轮调度。",
            ["requestAnimationFrame 在事件循环里怎么理解？"],
            ["builtin_vue_reactivity", "builtin_frontend_performance"],
        ),
        _builtin_item(
            "builtin_vue_reactivity",
            "web_frontend",
            "framework",
            "Vue3 响应式和 Vue2 相比，核心变化是什么？",
            ["Vue3", "响应式", "Proxy", "defineProperty"],
            ["Proxy", "依赖收集", "嵌套对象", "性能"],
            "Vue3 主要用 Proxy 取代 defineProperty，拦截能力更完整，响应式实现更统一。",
            ["为什么 Vue3 在数组和对象新增属性上体验更好？"],
            ["builtin_event_loop", "builtin_frontend_performance"],
        ),
        _builtin_item(
            "builtin_frontend_performance",
            "web_frontend",
            "performance",
            "前端性能优化你一般从哪些层面入手？",
            ["性能优化", "首屏", "资源加载", "缓存", "代码分割"],
            ["网络优化", "渲染优化", "资源体积", "缓存策略"],
            "前端性能通常从网络、资源体积、渲染过程和缓存策略几个层面一起优化。",
            ["长列表卡顿你通常怎么处理？"],
            ["builtin_event_loop", "builtin_browser_cache"],
        ),
        _builtin_item(
            "builtin_browser_cache",
            "web_frontend",
            "network",
            "强缓存和协商缓存有什么区别？它们分别解决什么问题？",
            ["强缓存", "协商缓存", "ETag", "Last-Modified"],
            ["是否发请求", "资源复用", "ETag", "Last-Modified"],
            "强缓存直接命中本地资源，协商缓存需要服务端确认资源是否变化。",
            ["前端发布后如何尽量避免缓存导致的旧资源问题？"],
            ["builtin_frontend_performance", "builtin_vue_reactivity"],
        ),
    ]

    return {
        "role_profiles": RAG_ROLE_PROFILES,
        "items": data_engineer_items + web_frontend_items,
        "metadata": {
            "source": "builtin",
            "path": "",
        },
    }


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _extract_terms(text: str) -> List[str]:
    lowered = _normalize_text(text)
    ascii_terms = re.findall(r"[a-z0-9_+#.-]+", lowered)
    chinese_terms = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    return ascii_terms + chinese_terms


def _cosine_similarity(left: Counter[str], right: Counter[str]) -> float:
    if not left or not right:
        return 0.0
    dot = sum(left[token] * right.get(token, 0) for token in left)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if not left_norm or not right_norm:
        return 0.0
    return dot / (left_norm * right_norm)


class KnowledgeBase:
    def __init__(self, payload: Dict[str, Any]) -> None:
        self.role_profiles: Dict[str, Dict[str, Any]] = payload.get("role_profiles", {})
        self.items: List[Dict[str, Any]] = payload.get("items", [])
        self.metadata: Dict[str, Any] = payload.get("metadata", {})
        self.source_name = str(self.metadata.get("source", "unknown")).strip() or "unknown"
        self.source_path = str(self.metadata.get("path", "")).strip()
        self.item_by_id: Dict[str, Dict[str, Any]] = {}
        self.role_items: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.graph: Dict[str, set[str]] = defaultdict(set)
        self.vectors: Dict[str, Counter[str]] = {}
        self.question_index: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

        for item in self.items:
            item_id = item["id"]
            self.item_by_id[item_id] = item
            self.role_items[item["role"]].append(item)
            self.vectors[item_id] = self._build_vector(item)
            signature = self._question_signature(item.get("question", ""))
            if signature:
                self.question_index[signature].append(item)
            for related in item.get("related_nodes", []):
                self.graph[item_id].add(related)
                self.graph[related].add(item_id)

        self.role_counts: Dict[str, int] = {
            role: len(items) for role, items in self.role_items.items()
        }
        self.vector_retriever, self.vector_error = self._build_vector_retriever()
        self.vector_last_error: str | None = None
        self.retrieval_mode = "hybrid" if self.vector_retriever is not None else "lexical"

    @classmethod
    def load_default(cls) -> "KnowledgeBase":
        backend_dir = Path(__file__).resolve().parents[1]
        rag_payload = _build_interview_system_payload(backend_dir.parent)
        if not rag_payload:
            logging.warning(
                "No interview_system knowledge base payload found. Falling back to built-in interview items."
            )
            rag_payload = _build_builtin_payload()
        return cls(rag_payload)

    @staticmethod
    def normalize_role(role: str) -> str:
        return _normalize_role_name(role)

    @staticmethod
    def role_collection_name(role: str) -> str:
        normalized_role = _normalize_role_name(role)
        return ROLE_COLLECTIONS.get(normalized_role, f"{normalized_role}_interviews")

    @staticmethod
    def _question_signature(text: Any) -> str:
        cleaned = _sanitize_question_text(str(text or "")).lower()
        cleaned = re.sub(r"[\s`'\"“”‘’·，,。！？!?；;：:（）()【】\[\]<>《》/\\\\|]+", "", cleaned)
        return cleaned[:160]

    @staticmethod
    def _build_vector_retriever() -> tuple[Any | None, str | None]:
        project_dir = Path(__file__).resolve().parents[2]
        try:
            return InterviewSystemVectorRetrieverAdapter(project_dir), None
        except Exception as exc:  # noqa: BLE001
            logging.info("Vector retriever unavailable, fallback to lexical search: %s", exc)
            return None, str(exc)

    def _build_vector(self, item: Dict[str, Any]) -> Counter[str]:
        bag: List[str] = []
        text_fields = [
            item.get("question", ""),
            item.get("excellent_answer", ""),
            " ".join(item.get("keywords", [])),
            " ".join(item.get("expected_points", [])),
            " ".join(item.get("followups", [])),
            " ".join(item.get("tags", [])),
        ]
        for field in text_fields:
            bag.extend(_extract_terms(str(field)))
        return Counter(bag)

    def role_label(self, role: str) -> str:
        normalized_role = self.normalize_role(role)
        return self.role_profiles.get(normalized_role, {}).get("label", normalized_role)

    def role_prompt(self, role: str) -> str:
        normalized_role = self.normalize_role(role)
        return self.role_profiles.get(normalized_role, {}).get("prompt", "")

    def stats(self) -> Dict[str, Any]:
        role_counts = {
            role: self.role_counts.get(role, 0)
            for role in sorted(self.role_profiles.keys())
            if self.role_counts.get(role, 0) > 0
        }
        return {
            "source": self.source_name,
            "path": self.source_path,
            "items": len(self.items),
            "retrieval_mode": self.retrieval_mode,
            "vector_ready": self.vector_retriever is not None,
            "vector_error": self.vector_error,
            "vector_last_error": self.vector_last_error,
            "role_counts": role_counts,
            "collection_map": {
                role: self.role_collection_name(role)
                for role in role_counts
            },
        }

    @staticmethod
    def _seed_index(selection_seed: str, size: int) -> int | None:
        if size <= 0:
            return None
        cleaned_seed = str(selection_seed).strip()
        match = re.fullmatch(r"(?:opening-|seed-|index:)?(\d+)", cleaned_seed)
        if not match:
            return None
        return int(match.group(1)) % size

    @staticmethod
    def _select_candidate(
        items: List[Dict[str, Any]],
        selection_seed: str = "",
    ) -> Dict[str, Any] | None:
        if not items:
            return None
        cleaned_seed = str(selection_seed).strip()
        if not cleaned_seed:
            return items[0]
        direct_index = KnowledgeBase._seed_index(cleaned_seed, len(items))
        if direct_index is not None:
            return items[direct_index]
        digest = hashlib.sha1(cleaned_seed.encode("utf-8")).hexdigest()
        index = int(digest[:8], 16) % len(items)
        return items[index]

    def _rank_candidates(
        self,
        requested_role: str,
        items: Iterable[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        ranked = sorted(
            items,
            key=lambda item: (
                _role_domain_score(requested_role, item),
                _role_category_weight(requested_role, item),
                _question_quality_score(item),
                len(str(item.get("question", "")).strip()),
            ),
            reverse=True,
        )
        return ranked

    def opening_item(
        self,
        role: str,
        exclude_ids: Iterable[str] | None = None,
        selection_seed: str = "",
    ) -> Dict[str, Any] | None:
        requested_role = str(role).strip()
        role = self.normalize_role(role)
        excluded = set(exclude_ids or [])
        candidates = [
            item
            for item in self.role_items.get(role, [])
            if item["id"] not in excluded
        ]
        ranked = self._rank_candidates(requested_role, candidates)
        non_builtin_ranked = [item for item in ranked if not str(item.get("id", "")).startswith("builtin_")]
        preferred_ranked = non_builtin_ranked or ranked
        opening_ranked = [item for item in preferred_ranked if _is_opening_candidate(item)]
        domain_filtered = [item for item in opening_ranked if _role_domain_score(requested_role, item) > 0]
        if domain_filtered:
            opening_ranked = domain_filtered
        pool = opening_ranked[:120] if len(opening_ranked) > 120 else opening_ranked
        if not pool:
            pool = preferred_ranked[:120] if len(preferred_ranked) > 120 else preferred_ranked
        if not pool:
            pool = ranked[:120] if len(ranked) > 120 else ranked
        return self._select_candidate(pool, selection_seed)

    def browse_items(
        self,
        role: str,
        exclude_ids: Iterable[str] | None = None,
        limit: int = 24,
    ) -> List[Dict[str, Any]]:
        requested_role = str(role).strip()
        search_all_roles = requested_role.lower() in {"all", "global", "*"}
        normalized_role = "all" if search_all_roles else self.normalize_role(role)
        excluded = set(exclude_ids or [])
        candidates = (
            [item for item in self.items if item["id"] not in excluded]
            if search_all_roles
            else [
                item
                for item in self.role_items.get(normalized_role, [])
                if item["id"] not in excluded
            ]
        )
        ranked = self._rank_candidates("" if search_all_roles else requested_role, candidates)
        non_builtin_ranked = [item for item in ranked if not str(item.get("id", "")).startswith("builtin_")]
        preferred = non_builtin_ranked or ranked
        return preferred[: max(1, int(limit))]

    def _resolve_vector_hit(
        self,
        role: str,
        hit: Dict[str, Any],
    ) -> Dict[str, Any] | None:
        normalized_role = self.normalize_role(role)
        raw_id = str(hit.get("id", "")).strip()
        collection_name = str(hit.get("collection_name", "")).strip()
        if raw_id:
            direct_item = self.item_by_id.get(raw_id)
            if direct_item and self.normalize_role(direct_item.get("role", "")) == normalized_role:
                return direct_item
        if raw_id and collection_name:
            chroma_item_id = f"chroma_{collection_name}_{raw_id}"
            item = self.item_by_id.get(chroma_item_id)
            if item and self.normalize_role(item.get("role", "")) == normalized_role:
                return item

        signature = self._question_signature(hit.get("question", ""))
        if signature:
            for item in self.question_index.get(signature, []):
                if self.normalize_role(item.get("role", "")) == normalized_role:
                    return item
        return None

    def vector_search(
        self,
        role: str,
        query: str,
        exclude_ids: Iterable[str] | None = None,
        limit: int = DEFAULT_VECTOR_SEARCH_LIMIT,
        tag_filter: str | None = None,
    ) -> List[Dict[str, Any]]:
        cleaned_query = str(query or "").strip()
        if not cleaned_query or self.vector_retriever is None:
            return []

        normalized_role = self.normalize_role(role)
        collection_name = self.role_collection_name(normalized_role)
        excluded = set(exclude_ids or [])
        desired_limit = max(1, int(limit))

        try:
            raw_hits = self.vector_retriever.search(
                query=cleaned_query[:MAX_VECTOR_QUERY_CHARS],
                collection_name=collection_name,
                top_k=max(desired_limit * 3, desired_limit),
                tag_filter=tag_filter,
            )
        except Exception as exc:  # noqa: BLE001
            self.vector_last_error = str(exc)
            logging.warning("Vector search failed for role=%s collection=%s: %s", normalized_role, collection_name, exc)
            return []
        self.vector_last_error = None

        results: List[Dict[str, Any]] = []
        seen_ids = set()
        for rank, hit in enumerate(raw_hits, start=1):
            item = self._resolve_vector_hit(normalized_role, hit)
            if item is None:
                continue
            item_id = item["id"]
            if item_id in excluded or item_id in seen_ids:
                continue
            hydrated_item = dict(item)
            hydrated_item["_vector_rank"] = rank
            hydrated_item["_vector_distance"] = hit.get("distance")
            hydrated_item["_vector_collection"] = collection_name
            results.append(hydrated_item)
            seen_ids.add(item_id)
            if len(results) >= desired_limit:
                break
        return results

    def search(
        self,
        role: str,
        query: str,
        exclude_ids: Iterable[str] | None = None,
        preferred_topics: Iterable[str] | None = None,
        limit: int = 3,
    ) -> List[Dict[str, Any]]:
        requested_role = str(role).strip()
        search_all_roles = requested_role.lower() in {"all", "global", "*"}
        role = "all" if search_all_roles else self.normalize_role(role)
        excluded = set(exclude_ids or [])
        preferred = [topic for topic in preferred_topics or [] if topic]
        cleaned_query = str(query or "").strip()
        if not cleaned_query:
            return self.browse_items(role, exclude_ids=excluded, limit=limit)

        query_vector = Counter(_extract_terms(query))
        query_terms = {term for term in query_vector.keys() if term}
        normalized = _normalize_text(query)
        vector_rank_map: Dict[str, int] = {}
        vector_distance_map: Dict[str, Any] = {}

        if search_all_roles:
            per_role_limit = max(min(limit * 2, 24), 8)
            for role_key in self.role_items.keys():
                role_hits = self.vector_search(role_key, cleaned_query, exclude_ids=excluded, limit=per_role_limit)
                for fallback_rank, item in enumerate(role_hits, start=1):
                    item_id = str(item.get("id", "")).strip()
                    if not item_id:
                        continue
                    rank_value = int(item.get("_vector_rank", fallback_rank))
                    current_rank = vector_rank_map.get(item_id)
                    if current_rank is None or rank_value < current_rank:
                        vector_rank_map[item_id] = rank_value
                        vector_distance_map[item_id] = item.get("_vector_distance")
            candidate_items = [item for item in self.items if item["id"] not in excluded]
        else:
            vector_hits = self.vector_search(role, cleaned_query, exclude_ids=excluded, limit=max(limit * 2, 8))
            vector_rank_map = {
                item["id"]: int(item.get("_vector_rank", index + 1))
                for index, item in enumerate(vector_hits)
            }
            vector_distance_map = {
                item["id"]: item.get("_vector_distance")
                for item in vector_hits
            }
            candidate_items = self.role_items.get(role, [])
        ranked: List[tuple[float, Dict[str, Any]]] = []

        for item in candidate_items:
            item_id = item["id"]
            if item_id in excluded:
                continue
            similarity = _cosine_similarity(query_vector, self.vectors[item_id])
            keyword_terms = {
                term
                for term in _extract_terms(" ".join(str(keyword) for keyword in item.get("keywords", [])))
                if term
            }
            expected_terms = {
                term
                for term in _extract_terms(" ".join(str(point) for point in item.get("expected_points", [])))
                if term
            }
            tag_terms = {
                term
                for term in _extract_terms(" ".join(str(tag) for tag in item.get("tags", [])))
                if term
            }
            question_text = _normalize_text(item.get("question", ""))
            answer_text = _normalize_text(item.get("excellent_answer", ""))
            followup_text = _normalize_text(" ".join(str(point) for point in item.get("followups", [])))
            keyword_hits = len(query_terms & keyword_terms)
            expected_hits = len(query_terms & expected_terms)
            tag_hits = len(query_terms & tag_terms)
            text_hits = sum(
                1
                for term in query_terms
                if term and (term in question_text or term in answer_text or term in followup_text)
            )
            preferred_bonus = 0.0
            for topic in preferred:
                if topic == item_id or topic in item.get("related_nodes", []) or topic in item.get("tags", []):
                    preferred_bonus += 0.3
            vector_rank = vector_rank_map.get(item_id)
            has_match_signal = (
                similarity > 0
                or keyword_hits > 0
                or expected_hits > 0
                or tag_hits > 0
                or text_hits > 0
                or vector_rank is not None
            )
            if not has_match_signal:
                continue
            category_bonus = _role_category_weight(requested_role, item) * 0.22
            domain_bonus = _role_domain_score(requested_role, item) * 0.24
            quality_bonus = max(_question_quality_score(item), 0.0) * 0.04
            vector_bonus = 0.0
            if vector_rank is not None:
                vector_bonus += 1.35 / (0.5 + float(vector_rank))
                raw_distance = vector_distance_map.get(item_id)
                if raw_distance is not None:
                    clipped_distance = min(max(float(raw_distance), 0.0), 1.2)
                    vector_bonus += max(0.0, 0.55 - clipped_distance) * 1.2
            score = (
                similarity
                + text_hits * 0.24
                + keyword_hits * 0.22
                + expected_hits * 0.15
                + tag_hits * 0.08
                + preferred_bonus
                + category_bonus
                + domain_bonus
                + quality_bonus
                + vector_bonus
            )
            ranked.append((score, item))

        ranked.sort(key=lambda item: item[0], reverse=True)
        return [item for score, item in ranked[:limit] if score > 0]

    def expand_related(
        self,
        seed_ids: Iterable[str],
        role: str,
        exclude_ids: Iterable[str] | None = None,
        limit: int = 3,
    ) -> List[Dict[str, Any]]:
        role = self.normalize_role(role)
        excluded = set(exclude_ids or [])
        candidates: List[Dict[str, Any]] = []
        for seed in seed_ids:
            for related_id in self.graph.get(seed, set()):
                item = self.item_by_id.get(related_id)
                if not item or item["role"] != role or related_id in excluded:
                    continue
                candidates.append(item)
        deduped: List[Dict[str, Any]] = []
        seen = set()
        for item in candidates:
            if item["id"] in seen:
                continue
            seen.add(item["id"])
            deduped.append(item)
        return deduped[:limit]

    def next_question(
        self,
        role: str,
        used_ids: Iterable[str],
        preferred_topics: Iterable[str] | None = None,
        retrieved_ids: Iterable[str] | None = None,
        selection_seed: str = "",
        query_text: str = "",
    ) -> Dict[str, Any] | None:
        requested_role = str(role).strip()
        role = self.normalize_role(role)
        excluded = set(used_ids or [])
        preferred = [topic for topic in preferred_topics or [] if topic]

        if str(query_text).strip():
            searched = self.search(
                requested_role,
                query_text,
                exclude_ids=excluded,
                preferred_topics=list(preferred) + [item_id for item_id in retrieved_ids or [] if item_id],
                limit=12,
            )
            non_builtin_search = [item for item in searched if not str(item.get("id", "")).startswith("builtin_")]
            ranked_search = self._rank_candidates(requested_role, non_builtin_search or searched)
            search_pool = ranked_search[:6] if len(ranked_search) > 6 else ranked_search
            selected = self._select_candidate(search_pool, selection_seed)
            if selected:
                return selected

        if preferred:
            preferred_candidates = [
                item
                for item in self.role_items.get(role, [])
                if item["id"] not in excluded
                and (
                    item["id"] in preferred
                    or any(topic in item.get("tags", []) for topic in preferred)
                    or any(topic in item.get("related_nodes", []) for topic in preferred)
                )
            ]
            ranked_preferred = self._rank_candidates(requested_role, preferred_candidates)
            selected = self._select_candidate(ranked_preferred[:80], selection_seed)
            if selected:
                return selected

        related = self.expand_related(retrieved_ids or [], role, exclude_ids=excluded, limit=6)
        if related:
            ranked_related = self._rank_candidates(requested_role, related)
            selected = self._select_candidate(ranked_related, selection_seed)
            if selected:
                return selected

        return self.opening_item(requested_role, exclude_ids=excluded, selection_seed=selection_seed)

    def context_block(self, items: Iterable[Dict[str, Any]]) -> str:
        blocks: List[str] = []
        for item in items:
            blocks.append(
                "\n".join(
                    [
                        f"题目ID: {item['id']}",
                        f"分类: {item.get('category', 'technical')}",
                        f"问题: {item.get('question', '')}",
                        f"关键词: {', '.join(item.get('keywords', []))}",
                        f"要点: {'；'.join(item.get('expected_points', []))}",
                        f"优秀回答示例: {item.get('excellent_answer', '')}",
                    ]
                )
            )
        return "\n\n".join(blocks)

    def find_item(self, item_id: str) -> Dict[str, Any] | None:
        return self.item_by_id.get(item_id)
