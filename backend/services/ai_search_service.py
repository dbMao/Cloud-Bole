from __future__ import annotations

import asyncio
import json
import re
import time
import uuid
from dataclasses import dataclass, replace
from html import unescape as html_unescape
from typing import Any, Awaitable, Callable, Dict, Iterable, List
import httpx
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request


LLMGenerate = Callable[[str], Awaitable[str]]
FAST_TAVILY_WEB_RESULTS = 16
BALANCED_TAVILY_WEB_RESULTS = 40
INTERVIEW_TAVILY_WEB_RESULTS = 72
DEEP_TAVILY_WEB_RESULTS = 108
MAX_TAVILY_RESULTS_PER_QUERY = 20
VIDEO_THUMBNAIL_CACHE: Dict[str, str] = {}
PAGE_META_THUMBNAIL_CACHE: Dict[str, str] = {}
QUERY_SANITIZE_RE = re.compile("[^0-9A-Za-z一-龥+#.\\-]+")
TEMPLATE_LABEL_RE = re.compile(
    r"^\s*(?:#{1,6}\s*)?[【\[]?(?:一语中的|底层剖析|高频追问|面试辅导|面试辅导回答|面试辅导整理稿|快速整理结果|快速回答|建议回答路径|建议回答思路)[】\]]?\s*[：:]?\s*",
    re.IGNORECASE | re.MULTILINE,
)


class AISearchServiceError(RuntimeError):
    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class SearchDoc:
    id: str
    title: str
    url: str
    snippet: str
    score: float
    source_group: str
    source_type: str
    site_name: str
    thumbnail: str = ""
    favicon: str = ""
    author: str = ""
    published_at: str = ""
    duration: str = ""


@dataclass(frozen=True)
class TavilySearchPlan:
    web_target: int
    seed_web_target: int
    seed_doc_limit: int
    broad_query_count: int
    refine_query_count: int
    broad_depth: str
    refine_depth: str
    max_results: int
    timeout: int
    stage_one_domain_cap: int = 6
    final_domain_cap: int | None = 6
    video_query_count: int = 1
    extra_video_limit: int = 6
    video_timeout: int = 4
    video_max_results: int = 10
    video_depth: str = "basic"
    second_pass_query_count: int = 0


@dataclass(frozen=True)
class TavilySearchOutcome:
    docs: List[SearchDoc]
    search_attempts: int
    warning: str = ""


class AISearchService:
    def __init__(
        self,
        llm_generate: LLMGenerate | None = None,
        tavily_api_key: str = "",
    ) -> None:
        self.llm_generate = llm_generate
        self.tavily_api_key = tavily_api_key.strip()

    async def compose_sections(
        self,
        query: str,
        role: str,
        mode: str,
        docs: List[SearchDoc],
    ) -> List[Dict[str, Any]]:
        if not self.llm_generate:
            raise AISearchServiceError("回答模型当前不可用，无法继续生成正文。", status_code=503)
        generated = await self._generate_sections(query, role, mode, docs)
        if generated:
            return generated
        raise AISearchServiceError("回答生成失败，未能得到可用的正文结构。", status_code=502)

    def build_stream_answer_prompt(
        self,
        query: str,
        role: str,
        mode: str,
        docs: List[SearchDoc],
    ) -> str:
        prompt_docs = _select_prompt_docs(docs, query=query, role=role, limit=4 if mode == "fast" else 7)
        source_brief = "\n".join(
            f"[{index + 1}] title={doc.title} | site={doc.site_name} | group={doc.source_group} | snippet={doc.snippet[:220]}"
            for index, doc in enumerate(prompt_docs)
        )
        mode_instruction = {
            "fast": (
                "Give a short direct answer in Chinese. "
                "Start with the conclusion immediately, then give 3 to 5 concise next actions. "
                "Keep it light and natural."
            ),
            "interview": (
                "Write a high-quality Chinese answer with clear logic, practical depth, and natural narration. "
                "Make it genuinely useful for a candidate facing a real interview: help them understand the topic, explain it clearly, "
                "and naturally cover what stronger answers usually include when that adds value. "
                "Keep it like a polished technical coach instead of a mock interview template. "
                "Use readable markdown headings only when they genuinely help clarity."
            ),
            "deep": (
                "Write a longer research-style answer in Chinese with 5 to 8 readable sections. "
                "Cover the main line, grouped materials, engineering trade-offs, and a reading path. "
                "Do not use interview tone."
            ),
            "balanced": "Write a natural answer with clear explanation and useful next steps.",
        }.get(mode, "Write a natural, well-structured answer.")
        topic_hint = _topic_display_name(role)
        return (
            "You are 云端伯乐 AI, a thoughtful research assistant helping an engineer.\n"
            "Reply in Simplified Chinese.\n"
            f"User query: {query}\n"
            f"Topic hint: {topic_hint}\n"
            f"Mode: {mode}. {mode_instruction}\n"
            f"Sources:\n{source_brief}\n"
            "Write a natural answer based on these sources.\n"
            "Follow the user's actual question and do not force everything into a job-specific or interview-specific template.\n"
            "Start with the direct conclusion or recommended path instead of greetings.\n"
            "Use short paragraphs, natural narration, and polished markdown formatting when helpful.\n"
            "Never use rigid labels like 一语中的、底层剖析、高频追问.\n"
            "Do not output inline citation markers like [1] or [2] in the prose.\n"
            "Do not sound like a rigid study-note template or a process report.\n"
            "Do not invent sources, books, papers, or websites beyond the material above.\n"
        )

    def coerce_stream_sections(
        self,
        raw: str,
        query: str,
        role: str,
        mode: str,
        docs: List[SearchDoc],
    ) -> List[Dict[str, Any]]:
        normalized = _sections_from_text(raw, docs, query=query, role=role)
        if normalized:
            return normalized[:6]
        raise AISearchServiceError("回答生成结果不可解析，无法整理成可展示的正文。", status_code=502)

    def finalize_payload(self, prepared: Dict[str, Any], sections: List[Dict[str, Any]]) -> Dict[str, Any]:
        docs: List[SearchDoc] = prepared["docs"]
        query = str(prepared["query"])
        role = str(prepared["role"])
        mode_used = str(prepared["mode_used"])
        answer = "\n\n".join(section["content"] for section in sections if section.get("content")).strip()
        related_queries = self._build_related_queries(query, role, mode_used, docs)
        citations = _build_citations_for_sections(docs, sections)

        return {
            "session_id": prepared["session_id"],
            "query": query,
            "role": role,
            "mode_used": mode_used,
            "answer": answer,
            "sections": sections,
            "citations": citations,
            "references": prepared["references"],
            "related_queries": related_queries,
            "search_meta": prepared["search_meta"],
        }

    async def _search_web(self, query: str, mode: str, include_video: bool) -> TavilySearchOutcome:
        if not self.tavily_api_key:
            raise AISearchServiceError("Tavily API key 未配置，无法执行全网搜索。", status_code=503)

        plan = self._resolve_search_plan(mode)
        inferred_role = _resolve_role(None, query)
        search_attempts = 0
        errors: List[AISearchServiceError] = []

        web_variants = _build_query_variants(query, mode)
        broad_variants = web_variants[: plan.broad_query_count]
        refine_variants = web_variants[plan.broad_query_count : plan.broad_query_count + plan.refine_query_count]

        video_variants = _build_video_query_variants(query, mode)[: plan.video_query_count] if include_video else []
        video_task: asyncio.Task[tuple[List[List[SearchDoc]], List[AISearchServiceError]]] | None = None
        native_video_task: asyncio.Task[tuple[List[SearchDoc], List[AISearchServiceError], int]] | None = None
        if video_variants:
            video_task = asyncio.create_task(
                self._fetch_tavily_batches(
                    video_variants,
                    search_depth=plan.video_depth,
                    max_results=plan.video_max_results,
                    timeout_seconds=plan.video_timeout,
                )
            )
        if include_video:
            native_video_task = asyncio.create_task(
                self._fetch_native_video_docs(
                    query,
                    mode,
                    limit=plan.extra_video_limit,
                )
            )

        broad_batches, broad_errors = await self._fetch_tavily_batches(
            broad_variants,
            search_depth=plan.broad_depth,
            max_results=plan.max_results,
            timeout_seconds=plan.timeout,
        )
        search_attempts += len(broad_variants)
        errors.extend(broad_errors)

        collected_docs = [doc for batch in broad_batches for doc in batch]
        web_docs = self._rank_docs(collected_docs, want_video=False, domain_cap=plan.stage_one_domain_cap, query=query, role=inferred_role)

        if len(web_docs) < plan.web_target and refine_variants:
            refine_batches, refine_errors = await self._fetch_tavily_batches(
                refine_variants,
                search_depth=plan.refine_depth,
                max_results=plan.max_results,
                timeout_seconds=plan.timeout,
            )
            search_attempts += len(refine_variants)
            errors.extend(refine_errors)
            for batch in refine_batches:
                collected_docs.extend(batch)
            web_docs = self._rank_docs(collected_docs, want_video=False, domain_cap=plan.final_domain_cap, query=query, role=inferred_role)

        if mode == "deep" and plan.second_pass_query_count:
            first_pass_docs = self._rank_docs(
                collected_docs,
                want_video=False,
                domain_cap=plan.final_domain_cap,
                query=query,
                role=inferred_role,
            )[: plan.seed_doc_limit]
            followup_variants = _build_deep_followup_variants(query, first_pass_docs, role=inferred_role)[: plan.second_pass_query_count]
            if followup_variants:
                followup_batches, followup_errors = await self._fetch_tavily_batches(
                    followup_variants,
                    search_depth=plan.refine_depth,
                    max_results=plan.max_results,
                    timeout_seconds=plan.timeout + 1,
                )
                search_attempts += len(followup_variants)
                errors.extend(followup_errors)
                for batch in followup_batches:
                    collected_docs.extend(batch)
                web_docs = self._rank_docs(
                    collected_docs,
                    want_video=False,
                    domain_cap=plan.final_domain_cap,
                    query=query,
                    role=inferred_role,
                )

        video_docs: List[SearchDoc] = []
        native_video_docs: List[SearchDoc] = []
        if video_task is not None:
            video_batches, video_errors = await video_task
            search_attempts += len(video_variants)
            errors.extend(video_errors)
            video_docs = [doc for batch in video_batches for doc in batch]
        if native_video_task is not None:
            native_video_docs, native_video_errors, native_video_attempts = await native_video_task
            search_attempts += native_video_attempts
            errors.extend(native_video_errors)
        broad_video_docs = [doc for doc in collected_docs if getattr(doc, "source_type", "") == "video"]
        if video_docs or native_video_docs or broad_video_docs:
            video_docs = await self._finalize_video_docs(
                native_video_docs + video_docs + broad_video_docs,
                query=query,
                role=inferred_role,
                limit=plan.extra_video_limit,
            )

        if len(web_docs) < plan.web_target:
            if mode == "fast" and web_docs:
                docs = web_docs[: min(len(web_docs), plan.web_target)] + video_docs
                warning = f"Tavily 本轮搜索部分超时，先返回 {len(web_docs)} 条网页资料和 {len(video_docs)} 条视频资料。"
                return TavilySearchOutcome(docs=docs, search_attempts=search_attempts, warning=warning)
            if len(web_docs) >= _partial_success_threshold(mode):
                docs = web_docs[: min(len(web_docs), plan.web_target)] + video_docs
                warning = f"Tavily 本轮搜索未凑满目标数量，先返回 {len(web_docs)} 条网页资料和 {len(video_docs)} 条视频资料。"
                return TavilySearchOutcome(docs=docs, search_attempts=search_attempts, warning=warning)
            if errors:
                first_error = errors[0]
                raise AISearchServiceError(
                    f"Tavily 检索未能稳定返回至少 {plan.web_target} 条网页资料。上游错误：{first_error.message}",
                    status_code=first_error.status_code,
                )
            raise AISearchServiceError(
                f"Tavily 检索结果不足，至少需要 {plan.web_target} 条网页资料，当前仅拿到 {len(web_docs)} 条。",
                status_code=502,
            )

        docs = web_docs[: plan.web_target] + video_docs
        return TavilySearchOutcome(docs=docs, search_attempts=search_attempts)

    def _resolve_search_plan(self, mode: str) -> TavilySearchPlan:
        return {
            "fast": TavilySearchPlan(
                18,
                10,
                10,
                5,
                3,
                "basic",
                "advanced",
                12,
                8,
                stage_one_domain_cap=4,
                final_domain_cap=8,
                video_query_count=12,
                extra_video_limit=16,
                video_timeout=10,
                video_max_results=12,
                video_depth="basic",
            ),
            "balanced": TavilySearchPlan(
                36,
                12,
                12,
                6,
                4,
                "advanced",
                "advanced",
                14,
                11,
                stage_one_domain_cap=5,
                final_domain_cap=10,
                video_query_count=18,
                extra_video_limit=24,
                video_timeout=13,
                video_max_results=16,
                video_depth="advanced",
            ),
            "interview": TavilySearchPlan(
                48,
                16,
                16,
                6,
                5,
                "advanced",
                "advanced",
                15,
                13,
                stage_one_domain_cap=6,
                final_domain_cap=12,
                video_query_count=22,
                extra_video_limit=30,
                video_timeout=15,
                video_max_results=18,
                video_depth="advanced",
            ),
            "deep": TavilySearchPlan(
                72,
                22,
                22,
                7,
                7,
                "advanced",
                "advanced",
                16,
                15,
                stage_one_domain_cap=8,
                final_domain_cap=16,
                video_query_count=28,
                extra_video_limit=40,
                video_timeout=18,
                video_max_results=20,
                video_depth="advanced",
                second_pass_query_count=5,
            ),
        }.get(
            mode,
            TavilySearchPlan(
                36,
                12,
                12,
                6,
                4,
                "advanced",
                "advanced",
                14,
                11,
                stage_one_domain_cap=5,
                final_domain_cap=10,
                video_query_count=14,
                extra_video_limit=18,
                video_timeout=13,
                video_max_results=16,
                video_depth="advanced",
            ),
        )

    async def _fetch_tavily_batches(
        self,
        variants: List[Dict[str, Any]],
        *,
        search_depth: str,
        max_results: int,
        timeout_seconds: int,
    ) -> tuple[List[List[SearchDoc]], List[AISearchServiceError]]:
        if not variants:
            return [], []

        tasks = [
            asyncio.to_thread(
                self._call_tavily,
                item["query"],
                max_results,
                search_depth,
                timeout_seconds,
                item.get("include_domains", []),
            )
            for item in variants
        ]
        raw_batches = await asyncio.gather(*tasks, return_exceptions=True)

        batches: List[List[SearchDoc]] = []
        errors: List[AISearchServiceError] = []
        for batch in raw_batches:
            if isinstance(batch, Exception):
                errors.append(_coerce_search_error(batch))
                continue
            batches.append(batch)
        return batches, errors

    async def _fetch_native_video_docs(
        self,
        query: str,
        mode: str,
        *,
        limit: int,
    ) -> tuple[List[SearchDoc], List[AISearchServiceError], int]:
        if limit <= 0:
            return [], [], 0

        variants = _build_bilibili_video_query_variants(query, mode)
        if not variants:
            return [], [], 0

        variant_cap = {"fast": 3, "balanced": 4, "interview": 5, "deep": 6}.get(mode, 4)
        page_count = {"fast": 1, "balanced": 1, "interview": 2, "deep": 2}.get(mode, 1)
        page_size = max(8, min(12, limit))
        scheduled_queries = variants[:variant_cap]

        tasks: List[Awaitable[List[SearchDoc]]] = []
        search_attempts = 0
        for query_index, item_query in enumerate(scheduled_queries):
            for page in range(1, page_count + 1):
                search_attempts += 1
                tasks.append(
                    self._search_bilibili_videos(
                        item_query,
                        page=page,
                        page_size=page_size,
                        query_index=query_index,
                    )
                )

        raw_batches = await asyncio.gather(*tasks, return_exceptions=True)
        docs: List[SearchDoc] = []
        errors: List[AISearchServiceError] = []
        for batch in raw_batches:
            if isinstance(batch, Exception):
                errors.append(_coerce_search_error(batch))
                continue
            docs.extend(batch)
        return docs, errors, search_attempts

    async def _search_bilibili_videos(
        self,
        query: str,
        *,
        page: int,
        page_size: int,
        query_index: int,
    ) -> List[SearchDoc]:
        try:
            html = await asyncio.to_thread(
                _fetch_bilibili_search_html,
                query,
                page=page,
            )
        except urllib_error.URLError as exc:
            reason = str(getattr(exc, "reason", "") or exc).lower()
            if "timed out" in reason:
                raise AISearchServiceError("B 站视频搜索超时。", status_code=504) from exc
            raise AISearchServiceError("B 站视频搜索失败。", status_code=502) from exc
        except TimeoutError as exc:
            raise AISearchServiceError("B 站视频搜索超时。", status_code=504) from exc
        except Exception as exc:
            raise AISearchServiceError("B 站视频搜索失败。", status_code=502) from exc

        if not html or 'arcurl:"' not in html:
            raise AISearchServiceError("B 站搜索页没有返回可解析的视频卡片。", status_code=502)

        docs: List[SearchDoc] = []
        for index, match in enumerate(re.finditer(r'arcurl:"(?P<arcurl>[^"]+)"', html)):
            if len(docs) >= max(12, page_size * 2):
                break
            suffix = html[match.start() : min(len(html), match.start() + 9000)]
            bvid = _clean_text(_extract_js_string_field(suffix, "bvid"))
            raw_url = _decode_js_escaped(match.group("arcurl"))
            if bvid:
                raw_url = f"https://www.bilibili.com/video/{bvid}"
            else:
                raw_url = re.sub(r"^http://", "https://", raw_url, flags=re.IGNORECASE)
            url = _canonical_url(raw_url)
            if not url or "/video/" not in url.lower():
                continue
            prefix = html[max(0, match.start() - 2000) : match.start()]
            title = _strip_html_fragment(_decode_js_escaped(_extract_js_string_field(suffix, "title")))
            snippet = _strip_html_fragment(_decode_js_escaped(_extract_js_string_field(suffix, "description")))
            if not snippet:
                snippet = _strip_html_fragment(_decode_js_escaped(_extract_js_string_field(suffix, "desc")))
            if not url or not title or _looks_like_video_listing_page(url, title):
                continue
            duration = _normalize_duration(_decode_js_escaped(_extract_js_string_field(suffix, "duration")))
            published_at = _normalize_timestamp(_extract_js_numeric_field(suffix, "pubdate"))
            author = _strip_html_fragment(_decode_js_escaped(_extract_last_js_string_field(prefix, "author")))
            thumbnail = _normalize_media_url(_decode_js_escaped(_extract_js_string_field(suffix, "pic")), base_url=url)
            docs.append(
                SearchDoc(
                    id=f"bilibili-{bvid or abs(hash(url))}-{page}-{index}",
                    title=title,
                    url=url,
                    snippet=snippet[:420],
                    score=max(0.35, 1.08 - query_index * 0.08 - (page - 1) * 0.12 - index * 0.015),
                    source_group="video",
                    source_type="video",
                    site_name="bilibili.com",
                    thumbnail=thumbnail,
                    author=author,
                    published_at=published_at,
                    duration=duration,
                )
            )
        return docs

    def _rank_docs(
        self,
        docs: List[SearchDoc],
        *,
        want_video: bool,
        domain_cap: int | None,
        query: str = "",
        role: str = "",
    ) -> List[SearchDoc]:
        ranked: List[SearchDoc] = []
        seen_urls: set[str] = set()
        domain_counts: Dict[str, int] = {}

        for item in sorted(docs, key=lambda doc: _doc_rank_score(doc, query=query, role=role), reverse=True):
            is_video = item.source_type == "video"
            if want_video != is_video:
                continue
            if want_video and _looks_like_video_listing_page(item.url, item.title):
                continue
            if not _matches_role_relevance(item, query=query, role=role):
                continue
            key = _canonical_url(item.url).lower() or item.title.lower()
            if key in seen_urls:
                continue
            domain = _domain_bucket(item.url)
            if domain_cap is not None and domain and domain_counts.get(domain, 0) >= domain_cap:
                continue
            seen_urls.add(key)
            if domain:
                domain_counts[domain] = domain_counts.get(domain, 0) + 1
            ranked.append(item)
        return ranked

    async def _enrich_video_docs(self, docs: List[SearchDoc]) -> List[SearchDoc]:
        if not docs:
            return []

        tasks = [asyncio.to_thread(_resolve_best_video_thumbnail, doc) for doc in docs]
        thumbnails = await asyncio.gather(*tasks, return_exceptions=True)

        enriched: List[SearchDoc] = []
        for doc, thumbnail in zip(docs, thumbnails):
            if isinstance(thumbnail, Exception):
                enriched.append(doc)
                continue
            next_thumbnail = str(thumbnail or "").strip()
            if next_thumbnail and next_thumbnail != doc.thumbnail:
                enriched.append(replace(doc, thumbnail=next_thumbnail))
            else:
                enriched.append(doc)
        return enriched

    async def _finalize_video_docs(
        self,
        docs: List[SearchDoc],
        *,
        query: str,
        role: str,
        limit: int,
    ) -> List[SearchDoc]:
        if not docs or limit <= 0:
            return []

        ranked = self._rank_docs(
            docs,
            want_video=True,
            domain_cap=None,
            query=query,
            role=role,
        )
        if not ranked:
            return []

        candidate_limit = min(len(ranked), max(limit * 6, 48))
        enriched = await self._enrich_video_docs(ranked[:candidate_limit])

        candidates: List[SearchDoc] = []
        seen_urls: set[str] = set()
        for doc in enriched:
            thumbnail = str(doc.thumbnail or "").strip()
            if not thumbnail:
                continue
            key = _canonical_url(doc.url).lower() or doc.id
            if key in seen_urls:
                continue
            seen_urls.add(key)
            candidates.append(doc)
        if not candidates:
            return []
        return _select_diverse_video_docs(candidates, limit)

    def _call_tavily(
        self,
        query: str,
        max_results: int,
        search_depth: str,
        timeout_seconds: int,
        include_domains: List[str] | None = None,
    ) -> List[SearchDoc]:
        payload: Dict[str, Any] = {
            "query": query,
            "search_depth": search_depth,
            "include_answer": False,
            "include_images": True,
            "include_favicon": True,
            "include_image_descriptions": False,
            "include_raw_content": False,
            "max_results": max(1, min(max_results, MAX_TAVILY_RESULTS_PER_QUERY)),
            "topic": "general",
            "exclude_domains": [
                "wenku.baidu.com",
                "zhidao.baidu.com",
                "kanzhun.com",
                "zhipin.com",
                "lagou.com",
                "51job.com",
                "book118.com",
                "processmind.com",
                "tpfangchan.com",
                "cxlsa.com",
                "oryoy.com",
            ],
        }
        if include_domains:
            payload["include_domains"] = include_domains

        last_network_error: Exception | None = None
        body: Dict[str, Any] | None = None
        for attempt in range(3):
            try:
                with httpx.Client(timeout=timeout_seconds, http2=False, follow_redirects=True) as client:
                    response = client.post(
                        "https://api.tavily.com/search",
                        json=payload,
                        headers={
                            "Content-Type": "application/json",
                            "Authorization": f"Bearer {self.tavily_api_key}",
                        },
                    )
                if response.status_code >= 400:
                    detail = _extract_httpx_error_message(response)
                    raise AISearchServiceError(f"Tavily 请求失败：{detail}", status_code=response.status_code)
                body = response.json()
                break
            except AISearchServiceError:
                raise
            except httpx.TimeoutException as exc:
                last_network_error = exc
                if attempt < 2:
                    continue
                raise AISearchServiceError("Tavily 请求超时。", status_code=504) from exc
            except (httpx.ConnectError, httpx.ReadError, httpx.RemoteProtocolError, httpx.NetworkError) as exc:
                last_network_error = exc
                if attempt < 2:
                    continue
                raise AISearchServiceError("Tavily 网络连接不稳定，请稍后重试。", status_code=502) from exc
            except json.JSONDecodeError as exc:
                raise AISearchServiceError("Tavily 返回了无法解析的数据。", status_code=502) from exc

        if body is None:
            detail = str(last_network_error).strip() if last_network_error else "未知网络错误"
            raise AISearchServiceError(f"Tavily 请求失败：{detail}", status_code=502)

        results: List[SearchDoc] = []
        for index, item in enumerate(body.get("results", []) or []):
            url = str(item.get("url", "")).strip()
            title = _clean_text(item.get("title", ""))
            snippet = _clean_text(item.get("content", ""))
            if not url or not title:
                continue
            source_group, source_type = _classify_source(url)
            results.append(
                SearchDoc(
                    id=f"web-{abs(hash(url))}-{index}",
                    title=title,
                    url=url,
                    snippet=snippet[:420],
                    score=float(item.get("score") or 0.0),
                    source_group=source_group,
                    source_type=source_type,
                    site_name=_domain_label(url),
                    thumbnail=_extract_result_thumbnail(item, source_group=source_group),
                    favicon=_extract_result_favicon(item),
                )
            )
        return results

    async def _generate_sections(self, query: str, role: str, mode: str, docs: List[SearchDoc]) -> List[Dict[str, Any]]:
        assert self.llm_generate is not None
        if not docs:
            return []

        mode_instruction = {
            "fast": "Give a compact direct answer with a practical starting path.",
            "interview": (
                "Keep the answer natural, readable, and grounded in practical understanding. "
                "Make it useful for real interview communication, not just passive study notes."
            ),
            "deep": "Write a deeper answer with grouped materials, trade-offs, and a reading path.",
            "balanced": "Write a natural answer with a clear path and useful materials.",
        }.get(mode, "Write a natural, well-structured answer.")

        prompt_docs = _select_prompt_docs(docs, query=query, role=role, limit=5 if mode == "fast" else 8)
        source_brief = "\n".join(
            f"[{index + 1}] actual_source_id={doc.id} | title={doc.title} | site={doc.site_name} | group={doc.source_group} | snippet={doc.snippet[:220]}"
            for index, doc in enumerate(prompt_docs)
        )

        section_instruction = {
            "fast": "Keep it concise. One compact section or two short sections are enough.\n",
            "interview": (
                "Use 2 to 4 natural sections only when they genuinely help readability. "
                "Blend interview usefulness in organically, for example by clarifying what the interviewer really cares about "
                "or what a stronger explanation would naturally cover, but never use rigid interview-style labels.\n"
            ),
            "deep": "Use 4 to 7 readable sections.\n",
            "balanced": "Use 2 to 5 short readable sections or paragraphs.\n",
        }.get(mode, "Use a clear structure that fits the content.\n")
        topic_hint = _topic_display_name(role)

        prompt = (
            "You are 云端伯乐 AI, a knowledgeable and clear research assistant.\n"
            "Reply in Simplified Chinese.\n"
            f"User query: {query}\n"
            f"Topic hint: {topic_hint}\n"
            f"Mode: {mode}. {mode_instruction}\n"
            f"Sources:\n{source_brief}\n"
            "Write a direct Chinese answer grounded in the sources above.\n"
            "Stay close to the user's actual topic and intent instead of forcing a fixed岗位或面试模板。\n"
            "Do not open with greetings, summaries of your own process, or fake politeness.\n"
            "The tone should feel natural, friendly, and professional, similar to a polished native AI assistant.\n"
            "Never use rigid labels like 一语中的、底层剖析、高频追问.\n"
            "Do not output inline citation markers like [1] or [2] inside the prose.\n"
            f"{section_instruction}"
            "Prefer short paragraphs. Add titles only when they help readability.\n"
            'Return valid JSON only with schema: {"sections":[{"title":"...","content":"...","citations":["source-id-1","source-id-2"]}]}\n'
            "Use only the listed source-id tokens for citations, and do not invent references.\n"
        )

        try:
            timeout_seconds = {"fast": 10, "balanced": 26, "interview": 32, "deep": 55}.get(mode, 26)
            raw = await asyncio.wait_for(self.llm_generate(prompt), timeout=timeout_seconds)
            normalized = _coerce_sections_output(raw, prompt_docs, query=query, role=role)
            if normalized:
                return normalized[:6]
        except Exception:
            return []
        return []

    def _build_related_queries(self, query: str, role: str, mode: str, docs: List[SearchDoc]) -> List[str]:
        topic = _topic_hint(query)
        intents = _query_intents(query)
        normalized_topic = _normalize_topic_name(role)
        topic_label = {
            "cybersec": "网络安全",
            "web_frontend": "前端",
            "backend": "后端",
            "database": "数据库",
            "cloud": "云原生",
            "llm": "大模型",
            "mobile": "移动端",
            "algorithm": "算法",
            "system_design": "系统设计",
            "data": "数据",
        }.get(normalized_topic, topic)
        video_docs = [doc for doc in docs if doc.source_type == "video"]
        official_docs = [doc for doc in docs if doc.source_group == "official"]
        prompts: List[str] = []
        seen: set[str] = set()

        def push(text: str) -> None:
            cleaned = _clean_text(text).strip(" ，,。！？!?；;：:")
            if not cleaned:
                return
            normalized = cleaned.lower()
            if normalized == _clean_text(query).lower() or normalized in seen:
                return
            seen.add(normalized)
            prompts.append(cleaned)

        if intents["learning"]:
            push(f"把这条{topic_label}学习路线拆成 30 天计划")
            push("只保留最值得先看的 6 个视频和资料")
            if normalized_topic == "cybersec":
                push("给我配套的靶场、练习题和实战顺序")
            else:
                push(f"给我{topic_label}的练手项目和实践顺序")
            if video_docs:
                push("把右侧视频按先看顺序重新排一版")
            if official_docs:
                push("把官方文档和视频资料组合成一条更稳的学习路径")

        if intents["principle"]:
            push(f"用一个具体例子把{topic_label}讲透")
            push(f"{topic_label}最容易混淆的几个点是什么")
            push(f"如果真在项目里用{topic_label}，关键判断点有哪些")

        if intents["compare"]:
            push(f"把{topic_label}相关方案按适用场景重新对比一版")
            push("如果现在就要落地，应该怎么选")
            push("给我一个只看结论的决策版")

        if intents["practice"] or intents["debug"]:
            push(f"把{topic_label}拆成可执行的落地清单")
            push(f"给我{topic_label}的排查顺序和常见坑")
            push(f"给我一个真实项目里的{topic_label}示例")

        if mode == "interview":
            push("把这题压缩成 1 分钟能说清的口语化回答")
            push("如果面试官继续追问，最可能追哪几个点")
            push("把这题改成更像现场表达的版本")
            push("这题回答里最容易踩坑的地方是什么")

        if mode == "deep":
            push(f"把{topic_label}的资料按入门、进阶、深入三层重排")
            push("哪些值得精读，哪些快速扫一遍就够")
            push(f"继续补{topic_label}的高质量来源，少一点重复")
        elif mode == "fast":
            push(f"给我{topic_label}的极简版要点")
            push(f"用更白话的方式再讲一遍{topic_label}")
            push(f"只保留最值得先看的 3 个{topic_label}资料")
        else:
            push(f"继续补{topic_label}的高质量资料")
            push(f"把{topic_label}按基础、进阶、实践重新排一版")

        if not prompts:
            push(f"{topic_label}的核心概念和学习顺序是什么")
            push(f"{topic_label}最容易混淆的点有哪些")
            push(f"继续补充更高质量的{topic_label}资料")
        return prompts[:4]

    def _build_meta_summary(
        self,
        docs: List[SearchDoc],
        *,
        provider: str,
        search_attempts: int,
        guaranteed_min_web_count: int,
        warning: str = "",
    ) -> Dict[str, Any]:
        web_count = len([doc for doc in docs if doc.source_type != "video"])
        video_count = len([doc for doc in docs if doc.source_type == "video"])
        summary = f"已整理 {web_count} 条网页资料和 {video_count} 条视频资料。"
        if warning:
            summary = f"{summary} {warning}"
        return {
            "summary": summary,
            "web_count": web_count,
            "video_count": video_count,
            "provider": provider,
            "reference_count": len(docs),
            "search_attempts": search_attempts,
            "guaranteed_min_web_count": guaranteed_min_web_count,
            "warning": warning,
        }

    def _serialize_doc(self, doc: SearchDoc) -> Dict[str, Any]:
        return {
            "id": doc.id,
            "type": doc.source_type,
            "title": doc.title,
            "url": doc.url,
            "site_name": doc.site_name,
            "snippet": doc.snippet,
            "score": doc.score,
            "thumbnail": doc.thumbnail,
            "favicon": doc.favicon,
            "duration": doc.duration,
            "author": doc.author,
            "published_at": doc.published_at,
            "source_group": doc.source_group,
        }


def _build_citations_for_sections(docs: Iterable[SearchDoc], sections: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    doc_lookup = {doc.id: doc for doc in docs}
    ordered_ids: List[str] = []
    seen: set[str] = set()
    for section in sections:
        for source_id in section.get("citations", []) or []:
            normalized = str(source_id or "").strip()
            if not normalized or normalized in seen or normalized not in doc_lookup:
                continue
            seen.add(normalized)
            ordered_ids.append(normalized)

    if not ordered_ids:
        return []

    citations: List[Dict[str, Any]] = []
    for index, source_id in enumerate(ordered_ids, start=1):
        doc = doc_lookup[source_id]
        citations.append(
            {
                "citation_id": f"cite-{index}",
                "source_id": doc.id,
                "label": f"[{index}]",
                "anchor_text": doc.title,
                "paragraph_index": max(0, index - 1),
                "citation_index": index,
                "source_group": doc.source_group,
            }
        )
    return citations


TOPIC_ALIASES = {
    "auto": "general",
    "any": "general",
    "all": "general",
    "general": "general",
    "frontend": "web_frontend",
    "web_frontend": "web_frontend",
    "cybersec": "cybersec",
    "security": "cybersec",
    "backend": "backend",
    "server": "backend",
    "database": "database",
    "db": "database",
    "cloud": "cloud",
    "devops": "cloud",
    "llm": "llm",
    "ai": "llm",
    "mobile": "mobile",
    "algorithm": "algorithm",
    "algo": "algorithm",
    "system_design": "system_design",
    "architecture": "system_design",
    "data": "data",
}

TOPIC_PATTERNS = {
    "cybersec": r"(\bjwt\b|网安|网络安全|web安全|信息安全|安全|owasp|xss|csrf|sql注入|渗透|攻防|漏洞|ctf|鉴权|token|oauth|认证|授权|登录态|portswigger|tryhackme|hackthebox)",
    "web_frontend": r"(vue|react|typescript|javascript|前端|浏览器|html|css|vite|webpack|next\.?js|nuxt)",
    "backend": r"(spring ?boot|spring cloud|java后端|后端|java|golang|go语言|node\.?js|nestjs|express|fastapi|django|flask|微服务|api设计|orm|并发|jvm)",
    "database": r"(数据库|mysql|postgres|postgresql|redis|mongodb|sqlite|clickhouse|elasticsearch|sql\b|索引|事务|锁|binlog|查询优化)",
    "cloud": r"(kubernetes|k8s|docker|devops|云原生|容器|helm|terraform|aws|azure|gcp|阿里云|腾讯云|运维|监控|prometheus|grafana|ci/cd|cicd)",
    "llm": r"(大模型|llm|agent|rag|transformer|prompt|embedding|向量数据库|langchain|llamaindex|多模态|推理模型|openai|anthropic|gemini)",
    "mobile": r"(android|ios|swift|swiftui|kotlin|flutter|react native|移动端|安卓|objective-c|xcode)",
    "algorithm": r"(算法|数据结构|leetcode|刷题|动态规划|二叉树|图论|贪心|回溯|复杂度)",
    "system_design": r"(系统设计|架构设计|分布式|一致性|高并发|高可用|消息队列|缓存击穿|缓存雪崩|限流|熔断|负载均衡|cap\b|raft)",
    "data": r"(数据分析|机器学习|深度学习|pandas|numpy|tensorflow|pytorch|scikit|特征工程|统计|回归|分类|推荐系统|数据挖掘)",
}

TOPIC_HINT_TERMS = {
    "cybersec": ["网络安全", "安全", "owasp", "鉴权", "漏洞", "攻防"],
    "web_frontend": ["前端", "浏览器", "javascript", "typescript", "react", "vue"],
    "backend": ["后端", "api", "服务端", "spring", "nodejs", "fastapi"],
    "database": ["数据库", "sql", "事务", "索引", "redis", "postgresql"],
    "cloud": ["云原生", "kubernetes", "docker", "devops", "监控", "部署"],
    "llm": ["大模型", "llm", "agent", "rag", "prompt", "推理"],
    "mobile": ["移动端", "android", "ios", "flutter", "swift", "kotlin"],
    "algorithm": ["算法", "数据结构", "复杂度", "题解", "leetcode"],
    "system_design": ["系统设计", "分布式", "一致性", "高并发", "架构"],
    "data": ["数据分析", "机器学习", "pytorch", "tensorflow", "统计"],
}

TOPIC_DOMAIN_BOOSTS = {
    "cybersec": r"(owasp|auth0|ietf|jwt\.io|portswigger|kali\.org|tryhackme|hackthebox|freebuf|anquanke|seebug)",
    "web_frontend": r"(vuejs|react\.dev|developer\.mozilla|typescriptlang|vitejs|webpack\.js|nextjs|nuxt)",
    "backend": r"(spring\.io|docs\.oracle|go\.dev|nodejs\.org|expressjs|nestjs|fastapi|python\.org|docs\.python|gin-gonic|django)",
    "database": r"(postgresql|mysql|redis\.io|mongodb|sqlite|clickhouse|elastic\.co)",
    "cloud": r"(kubernetes\.io|docker\.com|aws\.amazon|cloud\.google|learn\.microsoft|azure|terraform\.io|helm\.sh|prometheus|grafana)",
    "llm": r"(openai|anthropic|huggingface|langchain|llamaindex|arxiv|aclanthology|paperswithcode|openreview)",
    "mobile": r"(developer\.android|developer\.apple|flutter\.dev|reactnative\.dev)",
    "algorithm": r"(leetcode|cp-algorithms|oi-wiki|geeksforgeeks)",
    "system_design": r"(martinfowler|microservices\.io|confluent|aws\.amazon|cloud\.google|azure|kubernetes\.io|nginx\.org|redis\.io)",
    "data": r"(scikit-learn|pytorch|tensorflow|kaggle|arxiv|paperswithcode)",
}

TOPIC_OFFTOPIC_PATTERNS = {
    "cybersec": r"(react|vue|ios|android|机器学习|人工智能|推荐系统|docker|k8s|后端学习路线|ui设计)",
    "web_frontend": r"(sql注入|渗透|owasp|漏洞利用|kali|ctf|docker|k8s|大模型训练)",
    "backend": r"(figma|ui设计|视觉设计|xcode|swiftui|sql注入|owasp)",
    "database": r"(figma|ui设计|swiftui|xcode|sql注入|xss|渗透)",
    "cloud": r"(figma|ui设计|flutter|swiftui|sql注入|xss)",
    "llm": r"(sql注入|xss|csrf|渗透|安卓逆向|ios开发)",
    "mobile": r"(sql注入|owasp|kubernetes|docker|langchain|rag)",
}

QUERY_STOPWORDS = {
    "帮我",
    "给我",
    "我想",
    "我要",
    "请问",
    "一下",
    "一份",
    "一个",
    "什么",
    "怎么",
    "如何",
    "哪些",
    "为什么",
    "讲讲",
    "介绍",
    "解释",
    "整理",
    "总结",
    "推荐",
    "资料",
    "教程",
    "学习",
    "路线",
    "路径",
    "问题",
    "回答",
    "give",
    "show",
    "tell",
    "help",
    "please",
    "what",
    "how",
    "why",
    "guide",
    "tutorial",
}

VIDEO_PLATFORM_GROUPS = [
    ["bilibili.com"],
    ["youtube.com", "youtu.be"],
    ["edu.51cto.com", "imooc.com", "study.163.com", "icourse163.org", "xuetangx.com", "open.163.com"],
    ["woniuxy.com", "kanxue.com", "ichunqiu.com", "ms08067.com", "bugbank.cn"],
    ["coursera.org", "udemy.com", "edx.org", "udacity.com", "frontendmasters.com", "pluralsight.com", "khanacademy.org", "ted.com"],
]
VIDEO_DOMAIN_RE = re.compile(
    r"(bilibili|youtube|youtu\.be|youku|iqiyi|vimeo|coursera|udemy|edx|udacity|icourse163|study\.163|open\.163|xuetangx|imooc|frontendmasters|pluralsight|khanacademy|ted|51cto)"
)
VIDEO_PATH_HINT_RE = re.compile(r"(/video/|/watch|/learn/|/course/|/lesson/|/playlist/|/classroom/|/lecture/)")
VIDEO_LISTING_RE = re.compile(
    r"(search|search-result|keyword=|query=|/all\?|/hashtag/|/courselist|/evaluation/list|/tag/|/topics?/|/results?)",
    re.IGNORECASE,
)
VIDEO_SPECIAL_PAGE_RE = re.compile(
    r"(woniuxy\.com/major/\d+|bugbank\.cn/(?:live|video|course)|ichunqiu\.com/(?:course|video|live)|ms08067\.com/(?:course|video|class))",
    re.IGNORECASE,
)


def _normalize_topic_name(value: str) -> str:
    raw = _clean_text(value or "").lower()
    return TOPIC_ALIASES.get(raw, raw)


def _topic_display_name(topic: str) -> str:
    return {
        "cybersec": "安全主题",
        "web_frontend": "前端主题",
        "backend": "后端主题",
        "database": "数据库主题",
        "cloud": "云原生 / 运维主题",
        "llm": "大模型主题",
        "mobile": "移动端主题",
        "algorithm": "算法主题",
        "system_design": "系统设计主题",
        "data": "数据主题",
        "general": "通用主题",
    }.get(_normalize_topic_name(topic), "通用主题")


def _infer_topic(query: str) -> str:
    lowered = _clean_text(query).lower()
    if not lowered:
        return "general"
    for topic in (
        "cybersec",
        "web_frontend",
        "database",
        "cloud",
        "llm",
        "mobile",
        "algorithm",
        "system_design",
        "backend",
        "data",
    ):
        pattern = TOPIC_PATTERNS.get(topic, "")
        if pattern and re.search(pattern, lowered):
            return topic
    return "general"


def _resolve_role(role: str | None, query: str) -> str:
    raw = _normalize_topic_name(role or "")
    if raw and raw not in {"", "auto", "general", "all", "any"}:
        return raw
    return _infer_topic(query)


def _normalize_mode(mode: str | None) -> str:
    value = _clean_text(mode or "balanced").lower()
    if value in {"fast", "quick"}:
        return "fast"
    if value in {"interview", "mentor"}:
        return "interview"
    if value in {"deep", "research"}:
        return "deep"
    return "balanced"


def _clean_text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _sanitize_query_text(value: Any) -> str:
    return QUERY_SANITIZE_RE.sub(" ", _clean_text(value)).strip()


def _strip_md(value: Any) -> str:
    text = str(value or "").replace("\r\n", "\n")
    text = re.sub(r"^\s*#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = TEMPLATE_LABEL_RE.sub("", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_json(text: str) -> Dict[str, Any]:
    stripped = text.strip()
    if stripped.startswith("{") and stripped.endswith("}"):
        return json.loads(stripped)
    match = re.search(r"\{[\s\S]*\}", stripped)
    if not match:
        raise ValueError("No JSON object found")
    return json.loads(match.group(0))


def _is_video_learning_url(url: str) -> bool:
    normalized = str(url or "").strip().lower()
    if not normalized:
        return False
    domain = _domain_label(normalized).lower()
    if VIDEO_DOMAIN_RE.search(domain):
        return True
    if re.search(r"(v\.qq\.com|edu\.51cto\.com)", domain):
        return True
    if VIDEO_SPECIAL_PAGE_RE.search(normalized):
        return True
    return bool(VIDEO_PATH_HINT_RE.search(normalized))


def _looks_like_video_listing_page(url: str, title: str = "") -> bool:
    normalized_url = str(url or "").strip().lower()
    normalized_title = _clean_text(title).lower()
    if not normalized_url:
        return False
    if not _is_video_learning_url(normalized_url):
        return False
    if VIDEO_LISTING_RE.search(normalized_url):
        return True
    if re.search(r"(搜索|搜索结果|课程列表|全部视频|合集列表|话题|标签)", normalized_title):
        return True
    if re.search(r"kanxue\.com/course\.htm", normalized_url):
        return True
    if re.search(r"ichunqiu\.com/?$", normalized_url):
        return True
    if re.search(r"(bilibili|youtube)", normalized_url) and not re.search(r"(/video/|watch\?v=|youtu\.be/)", normalized_url):
        return True
    return False


def _classify_source(url: str) -> tuple[str, str]:
    domain = _domain_label(url).lower()
    if _is_video_learning_url(url):
        return "video", "video"
    if re.search(r"(arxiv|aclanthology|acl|semanticscholar|paperswithcode|openreview|springer|ieee|acm|mdpi|nature)", domain):
        return "paper", "web"
    if re.search(r"(docs|developer|owasp|mozilla|react\.dev|vuejs|python\.org|spring\.io|fastapi|microsoft|cloudflare|openai|jwt\.io|auth0|ietf|portswigger|kali\.org|tryhackme|hackthebox)", domain):
        return "official", "web"
    if re.search(r"(juejin|csdn|segmentfault|cnblogs|zhihu|infoq|weixin|medium|freebuf|anquanke|seebug)", domain):
        return "community", "web"
    return "web", "web"


def _domain_label(url: str) -> str:
    try:
        return urllib_parse.urlparse(url).netloc.replace("www.", "")
    except Exception:
        return "网页资料"


def _domain_bucket(url: str) -> str:
    domain = _domain_label(url).lower()
    parts = [part for part in domain.split(".") if part]
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return domain


def _canonical_url(url: str) -> str:
    try:
        parsed = urllib_parse.urlparse(url)
        path = parsed.path.rstrip("/")
        return urllib_parse.urlunparse((parsed.scheme, parsed.netloc, path, "", "", ""))
    except Exception:
        return url


def _extract_nested_urls(value: Any) -> List[str]:
    urls: List[str] = []
    queue = [value]
    while queue:
        current = queue.pop(0)
        if isinstance(current, str):
            candidate = current.strip()
            if candidate.startswith("http"):
                urls.append(candidate)
            continue
        if isinstance(current, dict):
            for key in ("url", "image_url", "src"):
                candidate = str(current.get(key, "")).strip()
                if candidate.startswith("http"):
                    urls.append(candidate)
            for item in current.values():
                if isinstance(item, (list, dict)):
                    queue.append(item)
            continue
        if isinstance(current, list):
            queue.extend(current)
    return urls


def _normalize_media_url(url: str, *, base_url: str = "") -> str:
    candidate = str(url or "").strip()
    if not candidate:
        return ""
    if candidate.startswith("//"):
        candidate = f"https:{candidate}"
    elif base_url and not re.match(r"^https?://", candidate, flags=re.IGNORECASE):
        candidate = urllib_parse.urljoin(base_url, candidate)
    if "hdslb.com" in candidate.lower():
        candidate = re.sub(r"@[^/?#]+(?=$|\?)", "", candidate)
        candidate = re.sub(r"^http://", "https://", candidate, flags=re.IGNORECASE)
    if "x-oss-process=" in candidate.lower():
        parsed = urllib_parse.urlparse(candidate)
        query_pairs = urllib_parse.parse_qsl(parsed.query, keep_blank_values=True)
        filtered = [(key, value) for key, value in query_pairs if key.lower() != "x-oss-process"]
        candidate = urllib_parse.urlunparse(parsed._replace(query=urllib_parse.urlencode(filtered)))
    return candidate


def _request_headers_for_url(url: str, *, accept: str = "*/*") -> Dict[str, str]:
    parsed = urllib_parse.urlparse(str(url or "").strip())
    host = parsed.netloc.lower()
    origin = f"{parsed.scheme}://{parsed.netloc}/" if parsed.scheme in {"http", "https"} and parsed.netloc else ""
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    if accept:
        headers["Accept"] = accept
    if origin:
        headers["Referer"] = origin
    if "bilibili.com" in host or "hdslb.com" in host:
        headers["Referer"] = "https://www.bilibili.com/"
    elif "youtube.com" in host or "youtu.be" in host or "ytimg.com" in host:
        headers["Referer"] = "https://www.youtube.com/"
    elif "51cto.com" in host:
        headers["Referer"] = "https://edu.51cto.com/"
    elif "imooc.com" in host:
        headers["Referer"] = "https://www.imooc.com/"
    elif "study.163.com" in host or "open.163.com" in host or "icourse163.org" in host:
        headers["Referer"] = "https://study.163.com/"
    elif "xuetangx.com" in host:
        headers["Referer"] = "https://www.xuetangx.com/"
    elif "coursera.org" in host:
        headers["Referer"] = "https://www.coursera.org/"
    elif "udemy.com" in host:
        headers["Referer"] = "https://www.udemy.com/"
    elif "edx.org" in host:
        headers["Referer"] = "https://www.edx.org/"
    elif "woniuxy.com" in host:
        headers["Referer"] = "https://www.woniuxy.com/"
    elif "kanxue.com" in host:
        headers["Referer"] = "https://www.kanxue.com/"
    elif "ichunqiu.com" in host:
        headers["Referer"] = "https://www.ichunqiu.com/"
    elif "bugbank.cn" in host:
        headers["Referer"] = "https://www.bugbank.cn/"
    elif "ms08067.com" in host:
        headers["Referer"] = "https://www.ms08067.com/"
    return headers


def _video_platform_key(url: str) -> str:
    domain = _domain_label(url).lower()
    if "bilibili" in domain or "hdslb.com" in domain:
        return "bilibili"
    if "youtube" in domain or "youtu.be" in domain or "ytimg.com" in domain:
        return "youtube"
    if "51cto" in domain:
        return "51cto"
    if "imooc" in domain:
        return "imooc"
    if "icourse163" in domain or "study.163" in domain or "open.163" in domain:
        return "mooc163"
    if "xuetangx" in domain:
        return "xuetangx"
    if "coursera" in domain:
        return "coursera"
    if "udemy" in domain:
        return "udemy"
    if "edx" in domain:
        return "edx"
    if "udacity" in domain:
        return "udacity"
    if "frontendmasters" in domain:
        return "frontendmasters"
    if "pluralsight" in domain:
        return "pluralsight"
    if "khanacademy" in domain:
        return "khanacademy"
    if "ted" in domain:
        return "ted"
    if "woniuxy" in domain:
        return "woniuxy"
    if "kanxue" in domain:
        return "kanxue"
    if "ichunqiu" in domain:
        return "ichunqiu"
    if "bugbank" in domain:
        return "bugbank"
    if "ms08067" in domain:
        return "ms08067"
    return _domain_bucket(url) or domain or "video"


def _select_diverse_video_docs(docs: List[SearchDoc], limit: int) -> List[SearchDoc]:
    if limit <= 0:
        return []
    selected: List[SearchDoc] = []
    selected_keys: set[str] = set()
    platform_counts: Dict[str, int] = {}
    thresholds = [1]
    if limit >= 8:
        thresholds.append(2)
    if limit >= 14:
        thresholds.append(3)
    if limit >= 24:
        thresholds.append(4)
    thresholds.append(10**9)

    for threshold in thresholds:
        for doc in docs:
            if len(selected) >= limit:
                return selected
            key = _canonical_url(doc.url).lower() or doc.id
            if key in selected_keys:
                continue
            platform_key = _video_platform_key(doc.url)
            if platform_counts.get(platform_key, 0) >= threshold:
                continue
            selected.append(doc)
            selected_keys.add(key)
            platform_counts[platform_key] = platform_counts.get(platform_key, 0) + 1
    return selected[:limit]


def _strip_html_fragment(value: Any) -> str:
    text = html_unescape(str(value or ""))
    text = re.sub(r"<[^>]+>", " ", text)
    return _clean_text(text)


def _decode_js_escaped(value: Any) -> str:
    candidate = str(value or "").strip()
    if not candidate:
        return ""
    try:
        return json.loads(f'"{candidate}"')
    except Exception:
        return (
            candidate
            .replace("\\u002F", "/")
            .replace("\\u003C", "<")
            .replace("\\u003E", ">")
            .replace("\\n", "\n")
            .replace('\\"', '"')
        )


def _extract_js_string_field(text: str, field: str) -> str:
    matched = re.search(rf'{re.escape(field)}:"((?:\\.|[^"])*)"', text)
    return matched.group(1) if matched else ""


def _extract_last_js_string_field(text: str, field: str) -> str:
    matches = list(re.finditer(rf'{re.escape(field)}:"((?:\\.|[^"])*)"', text))
    if not matches:
        return ""
    return matches[-1].group(1)


def _extract_js_numeric_field(text: str, field: str) -> str:
    matched = re.search(rf"{re.escape(field)}:(\d+)", text)
    return matched.group(1) if matched else ""


def _normalize_duration(value: Any) -> str:
    raw = _clean_text(value)
    if not raw:
        return ""
    if re.fullmatch(r"\d+", raw):
        total_seconds = int(raw)
        if total_seconds <= 0:
            return ""
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"
    return raw


def _normalize_timestamp(value: Any) -> str:
    try:
        timestamp = int(float(value))
    except (TypeError, ValueError):
        return ""
    if timestamp <= 0:
        return ""
    try:
        return time.strftime("%Y-%m-%d", time.localtime(timestamp))
    except Exception:
        return ""


def _looks_low_quality_thumbnail(url: str) -> bool:
    normalized = str(url or "").strip().lower()
    if not normalized:
        return True
    return bool(
        re.search(
            r"(thumb-sprites|@100w_100h|@120w_120h|/100-100\.|/120-120\.|resize,m_fixed,h_120,w_120|unknow-100|default-avatar|sprite)",
            normalized,
        )
    )


def _extract_result_thumbnail(item: Dict[str, Any], *, source_group: str) -> str:
    candidates: List[str] = []
    raw_url = str(item.get("url", "")).strip()
    for key in ("thumbnail", "image", "image_url", "thumbnail_url"):
        candidate = _normalize_media_url(str(item.get(key, "")).strip(), base_url=raw_url)
        if candidate.startswith("http"):
            candidates.append(candidate)
    for key in ("images", "media", "thumbnails"):
        candidates.extend(_normalize_media_url(candidate, base_url=raw_url) for candidate in _extract_nested_urls(item.get(key)))
    if source_group == "video":
        derived = _derive_real_video_thumbnail(raw_url)
        if derived:
            return derived
        for candidate in candidates:
            if _looks_low_quality_thumbnail(candidate):
                continue
            if re.search(r"(bili|hdslb|ytimg|img\.youtube|cover|poster|thumb|course|lesson)", candidate.lower()):
                return candidate
        for candidate in candidates:
            if not _looks_low_quality_thumbnail(candidate):
                return candidate
    return candidates[0] if candidates else ""


def _derive_real_video_thumbnail(url: str) -> str:
    normalized = str(url or "").strip()
    if not normalized:
        return ""
    cached = VIDEO_THUMBNAIL_CACHE.get(normalized)
    if cached is not None:
        return cached

    derived = _derive_youtube_thumbnail(normalized)
    if not derived:
        derived = _fetch_bilibili_thumbnail(normalized)
    VIDEO_THUMBNAIL_CACHE[normalized] = derived
    return derived


def _derive_youtube_thumbnail(url: str) -> str:
    patterns = [
        r"(?:youtube\.com/watch\?v=|youtu\.be/)([^?&/#]+)",
        r"youtube\.com/embed/([^?&/#]+)",
    ]
    for pattern in patterns:
        matched = re.search(pattern, url, flags=re.IGNORECASE)
        if matched:
            video_id = matched.group(1).strip()
            if video_id:
                return f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
    return ""


def _fetch_page_thumbnail(url: str) -> str:
    normalized = str(url or "").strip()
    if not normalized:
        return ""
    cached = PAGE_META_THUMBNAIL_CACHE.get(normalized)
    if cached is not None:
        return cached
    if _looks_like_video_listing_page(normalized):
        PAGE_META_THUMBNAIL_CACHE[normalized] = ""
        return ""

    try:
        req = urllib_request.Request(
            normalized,
            headers=_request_headers_for_url(
                normalized,
                accept="text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            ),
        )
        with urllib_request.urlopen(req, timeout=4) as response:
            html = response.read(220000).decode("utf-8", errors="ignore")
    except Exception:
        PAGE_META_THUMBNAIL_CACHE[normalized] = ""
        return ""

    patterns = [
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
        r'<meta[^>]+name=["\']twitter:image(?::src)?["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image(?::src)?["\']',
        r'<meta[^>]+itemprop=["\']thumbnailUrl["\'][^>]+content=["\']([^"\']+)',
        r'<link[^>]+rel=["\']image_src["\'][^>]+href=["\']([^"\']+)',
        r'"thumbnailUrl"\s*:\s*\[\s*"([^"]+)"',
        r'"thumbnailUrl"\s*:\s*"([^"]+)"',
        r'"image"\s*:\s*"([^"]+)"',
        r'"cover(?:Url|_url)?"\s*:\s*"([^"]+)"',
        r'"poster"\s*:\s*"([^"]+)"',
        r'"pic"\s*:\s*"([^"]+)"',
        r'"share_pic"\s*:\s*"([^"]+)"',
    ]
    for pattern in patterns:
        matched = re.search(pattern, html, flags=re.IGNORECASE)
        if not matched:
            continue
        candidate = _normalize_media_url(_decode_js_escaped(matched.group(1)), base_url=normalized)
        if candidate.startswith("http") and not _looks_low_quality_thumbnail(candidate):
            PAGE_META_THUMBNAIL_CACHE[normalized] = candidate
            return candidate

    PAGE_META_THUMBNAIL_CACHE[normalized] = ""
    return ""


def _fetch_bilibili_search_html(query: str, *, page: int) -> str:
    params = urllib_parse.urlencode(
        {
            "keyword": query,
            "page": max(1, page),
            "order": "totalrank",
        }
    )
    req = urllib_request.Request(
        f"https://search.bilibili.com/video?{params}",
        headers=_request_headers_for_url(
            "https://search.bilibili.com/",
            accept="text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        ),
    )
    with urllib_request.urlopen(req, timeout=12) as response:
        return response.read().decode("utf-8", errors="ignore")


def _resolve_best_video_thumbnail(doc: SearchDoc) -> str:
    if _looks_like_video_listing_page(doc.url, doc.title):
        return ""

    current = _normalize_media_url(doc.thumbnail, base_url=doc.url)
    derived = _derive_real_video_thumbnail(doc.url)
    if derived:
        return derived
    if not current or _looks_low_quality_thumbnail(current):
        page_thumbnail = _fetch_page_thumbnail(doc.url)
        if page_thumbnail:
            return page_thumbnail
        return ""
    return current


def _fetch_bilibili_thumbnail(url: str) -> str:
    bvid_match = re.search(r"/video/(BV[0-9A-Za-z]+)", url, flags=re.IGNORECASE)
    aid_match = re.search(r"/video/av(\d+)", url, flags=re.IGNORECASE)
    api_url = ""
    if bvid_match:
        api_url = f"https://api.bilibili.com/x/web-interface/view?bvid={urllib_parse.quote(bvid_match.group(1))}"
    elif aid_match:
        api_url = f"https://api.bilibili.com/x/web-interface/view?aid={urllib_parse.quote(aid_match.group(1))}"
    if not api_url:
        return ""
    try:
        req = urllib_request.Request(
            api_url,
            headers=_request_headers_for_url(api_url, accept="application/json,text/plain,*/*"),
        )
        with urllib_request.urlopen(req, timeout=4) as response:
            payload = json.loads(response.read().decode("utf-8", errors="ignore"))
        data = payload.get("data", {}) if isinstance(payload, dict) else {}
        thumbnail = _normalize_media_url(str(data.get("pic", "")).strip(), base_url=url)
        return thumbnail if thumbnail.startswith("http") else ""
    except Exception:
        return ""


def _extract_result_favicon(item: Dict[str, Any]) -> str:
    for key in ("favicon", "favicon_url"):
        candidate = str(item.get(key, "")).strip()
        if candidate.startswith("http"):
            return candidate
    return ""


def _topic_hint(query: str) -> str:
    cleaned = _clean_text(query)
    if not cleaned:
        return "这个主题"
    hints = re.findall(r"[A-Za-z][A-Za-z0-9+#.-]*|[\u4e00-\u9fff]{2,}", cleaned)
    if not hints:
        return cleaned[:18]
    joined = " ".join(hints[:4]).strip()
    return joined or cleaned[:18]


def _partial_success_threshold(mode: str) -> int:
    if mode == "fast":
        return 6
    if mode == "interview":
        return 12
    if mode == "deep":
        return 20
    return 10


def _query_terms(query: str, role: str) -> List[str]:
    terms: List[str] = []
    for token in re.findall(r"[A-Za-z][A-Za-z0-9+#.-]*|[\u4e00-\u9fff]{2,}", query):
        normalized = token.lower()
        if normalized in QUERY_STOPWORDS:
            continue
        if len(normalized) < 2 and re.fullmatch(r"[a-z]", normalized):
            continue
        terms.append(normalized)
    topic = _normalize_topic_name(role)
    terms.extend(TOPIC_HINT_TERMS.get(topic, [])[:6])
    return list(dict.fromkeys(token for token in terms if token))


def _query_intents(query: str) -> Dict[str, bool]:
    lowered = _clean_text(query).lower()
    return {
        "learning": bool(re.search(r"(入门|学习|路线|路径|整理|梳理|资料|教程|怎么学|初学)", lowered)),
        "compare": bool(re.search(r"(区别|比较|对比|优缺点|选型|哪个好|差异)", lowered)),
        "principle": bool(re.search(r"(原理|机制|本质|为什么|底层|流程)", lowered)),
        "practice": bool(re.search(r"(实战|实践|项目|落地|案例|工程|应用)", lowered)),
        "debug": bool(re.search(r"(报错|异常|问题|排查|定位|修复|失败|bug)", lowered)),
        "research": bool(re.search(r"(论文|research|survey|综述|paper)", lowered)),
    }


def _topic_focus_terms(topic: str, *, video: bool = False) -> List[str]:
    normalized = _normalize_topic_name(topic)
    if normalized == "cybersec":
        return ["网络安全", "信息安全", "Web安全", "OWASP", "渗透测试", "漏洞挖掘", "漏洞分析", "TryHackMe", "HackTheBox"] if video else ["网络安全", "信息安全", "Web安全", "OWASP", "渗透测试", "漏洞分析", "安全实践"]
    if normalized == "web_frontend":
        return ["前端", "浏览器", "Vue", "React", "TypeScript", "工程化"]
    if normalized == "backend":
        return ["后端", "服务端", "API设计", "并发", "Spring", "FastAPI"]
    if normalized == "database":
        return ["数据库", "事务", "索引", "查询优化", "Redis", "PostgreSQL"]
    if normalized == "cloud":
        return ["云原生", "Kubernetes", "Docker", "DevOps", "部署", "监控"]
    if normalized == "llm":
        return ["大模型", "LLM", "Agent", "RAG", "Prompt", "推理"]
    if normalized == "mobile":
        return ["移动端", "Android", "iOS", "Flutter", "Swift", "Kotlin"]
    if normalized == "algorithm":
        return ["算法", "数据结构", "题解", "复杂度", "LeetCode"]
    if normalized == "system_design":
        return ["系统设计", "分布式", "高并发", "一致性", "架构"]
    if normalized == "data":
        return ["数据分析", "机器学习", "PyTorch", "TensorFlow", "统计"]
    return []


def _matches_role_relevance(doc: SearchDoc, *, query: str, role: str) -> bool:
    topic = _normalize_topic_name(role)
    haystack = f"{doc.title} {doc.snippet} {doc.site_name}".lower()
    lowered_query = query.lower()
    if re.search(r"\bjwt\b|鉴权|token|refresh token|session|登录态", lowered_query):
        return bool(re.search(r"(jwt|token|auth|oauth|session|认证|授权|登录态|owasp|ietf)", haystack))
    if topic == "cybersec":
        security_signal = re.search(r"(安全|security|owasp|xss|csrf|sql|渗透|漏洞|ctf|kali|jwt|token|auth|oauth|认证|授权|登录态|攻防|portswigger|tryhackme|hackthebox|freebuf|anquanke|seebug|web安全)", haystack)
        if not security_signal:
            return False
        if doc.source_type == "video":
            title_stack = f"{doc.title} {doc.url} {doc.site_name}".lower()
            title_security = re.search(r"(安全|security|owasp|xss|csrf|sql|渗透|漏洞|ctf|kali|jwt|token|auth|oauth|认证|授权|登录态|攻防|web安全|信息安全|src)", title_stack)
            trusted_security_platform = re.search(r"(ichunqiu|bugbank|woniuxy|51cto|ms08067|portswigger|tryhackme|hackthebox|kali|freebuf|anquanke|seebug)", title_stack)
            if not title_security and not trusted_security_platform:
                return False
    off_topic_pattern = TOPIC_OFFTOPIC_PATTERNS.get(topic, "")
    if off_topic_pattern and re.search(off_topic_pattern, haystack):
        return False
    topic_pattern = TOPIC_PATTERNS.get(topic, "")
    if doc.source_type == "video" and topic not in {"", "general"}:
        focus_terms = [term.lower() for term in _topic_focus_terms(topic, video=True)]
        focus_hit = any(term and term in haystack for term in focus_terms)
        if not focus_hit and not (topic_pattern and re.search(topic_pattern, haystack)):
            return False
    overlap = 0
    for token in _query_terms(query, role)[:18]:
        if token and token in haystack:
            overlap += 1
    if overlap >= 2:
        return True
    if topic in {"", "general"}:
        return True
    if not role:
        return True
    if topic_pattern and re.search(topic_pattern, haystack):
        return True
    if overlap >= 1 and doc.source_group in {"official", "paper", "community"}:
        return True
    return doc.source_group in {"official", "paper"}


def _doc_rank_score(doc: SearchDoc, *, query: str, role: str) -> float:
    haystack = f"{doc.title} {doc.snippet} {doc.site_name}".lower()
    score = float(doc.score) * 100
    score += {"video": 26, "official": 22, "paper": 16, "community": 8, "web": 2}.get(doc.source_group, 0)
    lowered_query = query.lower()
    topic = _normalize_topic_name(role)
    intents = _query_intents(query)

    for token in _query_terms(query, role):
        if token in haystack:
            score += 10 if len(token) > 3 else 5

    domain = doc.site_name.lower()
    if re.search(r"(reddit|voylead|coze|processon|jobs|linkedin|indeed|michaelpage|zhipin|lagou|51job|zhidao|wenku|news)", domain):
        score -= 45
    if re.search(r"(owasp|auth0|ietf|jwt\.io|portswigger|kali\.org|tryhackme|hackthebox|vuejs|react\.dev|developer\.mozilla|python\.org|spring\.io|fastapi|microsoft|cloudflare|freebuf|anquanke|seebug|postgresql|mysql|redis\.io|mongodb|openai|anthropic|huggingface|kubernetes\.io|docker\.com)", domain):
        score += 24
    if doc.source_type == "video" and re.search(r"(bilibili|youtube|coursera|udemy|edx|udacity|icourse163|study\.163|open\.163|xuetangx|imooc|frontendmasters|pluralsight|khanacademy|ted|edu\.51cto|woniuxy|ichunqiu|bugbank|ms08067)", domain):
        score += 26
    boost_pattern = TOPIC_DOMAIN_BOOSTS.get(topic, "")
    if boost_pattern and re.search(boost_pattern, domain):
        score += 26
    if re.search(r"\bjwt\b|鉴权|token|refresh token|session|登录态", lowered_query):
        if re.search(r"(owasp|jwt\.io|ietf)", domain):
            score += 40
        elif "auth0" in domain:
            score += 18
        if not re.search(r"(jwt|token|auth|oauth|session|认证|授权|登录态|owasp|ietf)", haystack):
            score -= 110
    if re.search(r"(网安|安全|owasp|xss|csrf|sql注入|渗透)", lowered_query):
        if re.search(r"(owasp|portswigger|tryhackme|hackthebox|kali\.org)", domain):
            score += 26
        if not re.search(r"(安全|security|owasp|xss|csrf|sql|渗透|漏洞|ctf|kali|linux|jwt|攻防|portswigger|tryhackme|hackthebox|freebuf|anquanke|seebug)", haystack):
            score -= 140
        if re.search(r"(java|jdk|golang|go语言|spring|claude code|cursor|copilot)", haystack) and not re.search(r"(安全|security|owasp|jwt|token|认证|授权|漏洞|渗透|ctf|攻防)", haystack):
            score -= 180
    topic_pattern = TOPIC_PATTERNS.get(topic, "")
    if topic_pattern:
        if re.search(topic_pattern, haystack):
            score += 18
        else:
            score -= 8
    off_topic_pattern = TOPIC_OFFTOPIC_PATTERNS.get(topic, "")
    if off_topic_pattern and re.search(off_topic_pattern, haystack):
        score -= 52
    if re.search(r"(overview|roadmap|学习路径|入门|guide|best practice|最佳实践|cheatsheet|备忘)", haystack):
        score += 8
    if intents["learning"] and not intents["research"]:
        if doc.source_group == "paper":
            score -= 28
        if re.search(r"(教程|入门|学习路线|路线图|roadmap|guide|best practice|最佳实践|实战|课程|series|课|官方文档|documentation|docs)", haystack):
            score += 22
        if doc.source_type == "video" and re.search(r"(video|视频|教程|课程|course|lesson|playlist|lecture)", haystack):
            score += 20
    if intents["research"] and doc.source_group == "paper":
        score += 18
    return score


def _coerce_sections_output(raw: str, docs: List[SearchDoc], *, query: str, role: str) -> List[Dict[str, Any]]:
    try:
        payload = _extract_json(raw)
        sections = payload.get("sections", [])
        normalized = _normalize_sections_payload(sections, docs, query=query, role=role)
        if normalized:
            return normalized
    except Exception:
        pass
    jsonish_sections = _sections_from_jsonish_text(raw, docs, query=query, role=role)
    if jsonish_sections:
        return jsonish_sections
    return _sections_from_text(raw, docs, query=query, role=role)


def _normalize_sections_payload(sections: Any, docs: List[SearchDoc], *, query: str, role: str) -> List[Dict[str, Any]]:
    normalized: List[Dict[str, Any]] = []
    for section in sections if isinstance(sections, list) else []:
        title = _strip_md(section.get("title", ""))
        content = _strip_md(section.get("content", ""))
        citations = _normalize_section_citations(section.get("citations", []), docs)
        if not citations:
            citations = _select_section_citations(content, docs, query=query, role=role)
        if content:
            normalized.append(
                {
                    "type": "section",
                    "title": title,
                    "content": content,
                    "citations": citations[:3],
                }
            )
    return normalized


def _normalize_section_citations(items: Any, docs: List[SearchDoc]) -> List[str]:
    lookup = {doc.id: doc.id for doc in docs}
    indexed_lookup = {f"source-id-{index + 1}": doc.id for index, doc in enumerate(docs)}
    indexed_lookup.update({str(index + 1): doc.id for index, doc in enumerate(docs)})

    normalized: List[str] = []
    for item in items if isinstance(items, list) else []:
        token = str(item or "").strip()
        if not token:
            continue
        if token in lookup:
            normalized.append(token)
            continue
        lower = token.lower()
        if lower in indexed_lookup:
            normalized.append(indexed_lookup[lower])
            continue
        match = re.search(r"source-id-(\d+)", lower)
        if match:
            mapped = indexed_lookup.get(f"source-id-{match.group(1)}")
            if mapped:
                normalized.append(mapped)
    return list(dict.fromkeys(normalized))


def _select_section_citations(content: str, docs: List[SearchDoc], *, query: str, role: str, limit: int = 3) -> List[str]:
    snippet = _clean_text(content)
    if not docs:
        return []
    if not snippet:
        return [doc.id for doc in docs[:limit]]

    scored: List[tuple[float, SearchDoc]] = []
    score_query = f"{query} {snippet[:220]}".strip()
    for doc in docs:
        haystack = f"{doc.title} {doc.snippet} {doc.site_name}".lower()
        score = _doc_rank_score(doc, query=score_query, role=role)
        for token in _query_terms(score_query, role)[:18]:
            lowered = token.lower()
            if lowered and lowered in haystack:
                score += 12 if len(lowered) >= 4 else 6
        scored.append((score, doc))

    selected: List[str] = []
    seen_domains: set[str] = set()
    for _, doc in sorted(scored, key=lambda item: item[0], reverse=True):
        domain = _domain_bucket(doc.url)
        if domain and domain in seen_domains and len(seen_domains) < limit:
            continue
        selected.append(doc.id)
        if domain:
            seen_domains.add(domain)
        if len(selected) >= limit:
            break
    return selected[:limit]


def _sections_from_text(raw: str, docs: List[SearchDoc], *, query: str, role: str) -> List[Dict[str, Any]]:
    text = _strip_md(raw)
    if not text:
        return []
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return []

    sections: List[Dict[str, Any]] = []
    current_title = ""
    current_body: List[str] = []

    def flush_section() -> None:
        if not current_body:
            return
        content = _strip_md("\n".join(current_body).strip())
        citations = _select_section_citations(content, docs, query=query, role=role)
        sections.append(
            {
                "type": "section",
                "title": current_title,
                "content": content,
                "citations": citations[:3],
            }
        )

    for index, line in enumerate(lines):
        heading = _strip_md(line)
        next_line = _strip_md(lines[index + 1]) if index + 1 < len(lines) else ""
        looks_heading = bool(
            heading
            and next_line
            and len(heading) <= 18
            and not re.search(r"[。！？.!?：:]", heading)
        )
        if looks_heading:
            if current_body:
                flush_section()
                current_body = []
            current_title = heading
            continue
        current_body.append(line)

    if current_body:
        flush_section()

    if sections:
        return sections[:6]

    citations = _select_section_citations(text, docs, query=query, role=role)
    return [
        {
            "type": "section",
            "title": "",
            "content": text,
            "citations": citations[:3],
        }
    ]


def _sections_from_jsonish_text(raw: str, docs: List[SearchDoc], *, query: str, role: str) -> List[Dict[str, Any]]:
    pattern = re.compile(
        r'\{"title":"(?P<title>(?:\\.|[^"])*)","content":"(?P<content>(?:\\.|[^"])*)"(?:,"citations":\[(?P<citations>[^\]]*)\])?',
        re.DOTALL,
    )
    normalized: List[Dict[str, Any]] = []
    for match in pattern.finditer(raw):
        title = _decode_jsonish_fragment(match.group("title"))
        content = _decode_jsonish_fragment(match.group("content"))
        citations_raw = match.group("citations") or ""
        citations = re.findall(r'"([^"]+)"', citations_raw)
        normalized_citations = _normalize_section_citations(citations, docs)
        if not normalized_citations:
            normalized_citations = _select_section_citations(content, docs, query=query, role=role)
        if content:
            normalized.append(
                {
                    "type": "section",
                    "title": _strip_md(title),
                    "content": _strip_md(content),
                    "citations": normalized_citations[:3],
                }
            )
    return normalized[:6]


def _decode_jsonish_fragment(value: str) -> str:
    text = value.replace("\\n", "\n").replace("\\r", "\r").replace("\\t", "\t")
    text = text.replace('\\"', '"').replace("\\/", "/").replace("\\\\", "\\")
    return text.strip()


def _select_prompt_docs(docs: List[SearchDoc], *, query: str, role: str, limit: int) -> List[SearchDoc]:
    ranked = sorted(docs, key=lambda doc: _doc_rank_score(doc, query=query, role=role), reverse=True)
    selected: List[SearchDoc] = []
    seen_domains: Dict[str, int] = {}
    for doc in ranked:
        if doc.source_type == "video":
            continue
        domain = _domain_bucket(doc.url)
        if seen_domains.get(domain, 0) >= 2:
            continue
        seen_domains[domain] = seen_domains.get(domain, 0) + 1
        selected.append(doc)
        if len(selected) >= limit:
            break
    return selected or docs[:limit]


def _coerce_search_error(error: Exception) -> AISearchServiceError:
    if isinstance(error, AISearchServiceError):
        return error
    return AISearchServiceError(str(error).strip() or "Unknown search error", status_code=502)


def _extract_http_error_message(exc: urllib_error.HTTPError) -> str:
    try:
        raw = exc.read().decode("utf-8")
    except Exception:
        raw = ""
    if not raw:
        return "upstream error"
    try:
        payload = json.loads(raw)
    except Exception:
        lowered = raw.lower()
        if "usage limit" in lowered or "upgrade your plan" in lowered:
            return "Tavily 配额已用尽，当前无法继续联网检索。请更换可用的 Tavily Key，或等待配额重置后再试。"
        return raw[:200]

    detail = payload.get("detail")
    if isinstance(detail, dict):
        for key in ("error", "message", "detail"):
            value = detail.get(key)
            if isinstance(value, str) and value.strip():
                lowered = value.lower()
                if "usage limit" in lowered or "upgrade your plan" in lowered:
                    return "Tavily 配额已用尽，当前无法继续联网检索。请更换可用的 Tavily Key，或等待配额重置后再试。"
                return value.strip()
    if isinstance(detail, str) and detail.strip():
        lowered = detail.lower()
        if "usage limit" in lowered or "upgrade your plan" in lowered:
            return "Tavily 配额已用尽，当前无法继续联网检索。请更换可用的 Tavily Key，或等待配额重置后再试。"
        return detail.strip()
    for key in ("detail", "error", "message"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            lowered = value.lower()
            if "usage limit" in lowered or "upgrade your plan" in lowered:
                return "Tavily 配额已用尽，当前无法继续联网检索。请更换可用的 Tavily Key，或等待配额重置后再试。"
            return value.strip()
    return raw[:200]


def _extract_httpx_error_message(response: httpx.Response) -> str:
    raw = response.text or ""
    if not raw:
        return f"HTTP {response.status_code}"
    try:
        payload = response.json()
    except Exception:
        lowered = raw.lower()
        if "usage limit" in lowered or "upgrade your plan" in lowered:
            return "Tavily 配额已用尽，当前无法继续联网检索。请更换可用的 Tavily Key，或等待配额重置后再试。"
        if "deactivated" in lowered:
            return "Tavily Key 所属账户已停用，当前无法联网检索。请在 Tavily 后台重新启用该账户，或更换可用 Key。"
        if "unauthorized" in lowered:
            return "Tavily Key 无效或未授权，请检查并更换可用的 Tavily Key。"
        return raw[:200]

    detail = payload.get("detail")
    if isinstance(detail, dict):
        for key in ("error", "message", "detail"):
            value = detail.get(key)
            if isinstance(value, str) and value.strip():
                lowered = value.lower()
                if "usage limit" in lowered or "upgrade your plan" in lowered:
                    return "Tavily 配额已用尽，当前无法继续联网检索。请更换可用的 Tavily Key，或等待配额重置后再试。"
                if "deactivated" in lowered:
                    return "Tavily Key 所属账户已停用，当前无法联网检索。请在 Tavily 后台重新启用该账户，或更换可用 Key。"
                if "unauthorized" in lowered:
                    return "Tavily Key 无效或未授权，请检查并更换可用的 Tavily Key。"
                return value.strip()
    if isinstance(detail, str) and detail.strip():
        lowered = detail.lower()
        if "usage limit" in lowered or "upgrade your plan" in lowered:
            return "Tavily 配额已用尽，当前无法继续联网检索。请更换可用的 Tavily Key，或等待配额重置后再试。"
        if "deactivated" in lowered:
            return "Tavily Key 所属账户已停用，当前无法联网检索。请在 Tavily 后台重新启用该账户，或更换可用 Key。"
        if "unauthorized" in lowered:
            return "Tavily Key 无效或未授权，请检查并更换可用的 Tavily Key。"
        return detail.strip()
    return raw[:200]


def _build_query_variants(query: str, mode: str) -> List[Dict[str, Any]]:
    cleaned = _clean_text(query)
    safe_query = _sanitize_query_text(cleaned)
    topic = _resolve_role(None, safe_query)
    intents = _query_intents(safe_query)
    topic_terms = _topic_focus_terms(topic)
    lowered_query = safe_query.lower()

    variants: List[Dict[str, Any]] = [{"query": safe_query}]

    if topic_terms:
        variants.append({"query": f"{safe_query} {' '.join(topic_terms[:4])}"})

    if intents["learning"]:
        variants.extend(
            [
                {"query": f"{safe_query} 入门 学习路径 推荐资料"},
                {"query": f"{safe_query} 官方文档 最佳实践 阅读顺序"},
                {"query": f"{safe_query} 教程 课程 实战 资料"},
            ]
        )
    if intents["principle"]:
        variants.extend(
            [
                {"query": f"{safe_query} 原理 机制 底层实现"},
                {"query": f"{safe_query} 源码解析 流程"},
            ]
        )
    if intents["practice"]:
        variants.append({"query": f"{safe_query} 实战 项目 落地 案例"})
    if intents["debug"]:
        variants.append({"query": f"{safe_query} 排查 修复 踩坑"})
    if intents["compare"]:
        variants.append({"query": f"{safe_query} 区别 对比 取舍"})
    if intents["research"]:
        variants.append({"query": f"{safe_query} survey paper github"})

    if mode == "interview":
        variants.extend(
            [
                {"query": f"{safe_query} 源码解析 原理"},
                {"query": f"{safe_query} 常见面试题 踩坑"},
            ]
        )
    elif mode == "deep":
        variants.extend(
            [
                {"query": f"{safe_query} 深度解析 研究脉络 工程实践"},
                {
                    "query": f"{safe_query} survey paper github",
                    "include_domains": ["arxiv.org", "github.com", "stackoverflow.com", "juejin.cn", "cnblogs.com"],
                },
            ]
        )
    else:
        variants.append({"query": f"{safe_query} 推荐资料 最佳实践"})

    if topic == "cybersec":
        variants.extend(
            [
                {"query": f"{safe_query} 网络安全 Web安全 OWASP 学习路线"},
                {"query": f"{safe_query} 鉴权 漏洞 攻防 最佳实践"},
            ]
        )
        if re.search(r"\bjwt\b|鉴权|token|oauth|认证|授权|登录态", lowered_query):
            variants.extend(
                [
                    {"query": f"{safe_query} jwt.io Auth0 OWASP 官方文档"},
                    {"query": f"{safe_query} RFC 7519 JWT 鉴权 最佳实践"},
                ]
            )

    deduped: List[Dict[str, Any]] = []
    seen: set[str] = set()
    limit = 6 if mode == "fast" else 10 if mode == "interview" else 12 if mode == "deep" else 8
    for item in variants:
        item_query = _sanitize_query_text(item.get("query", ""))
        if not item_query:
            continue
        item = {**item, "query": item_query}
        key = f"{item_query}|{','.join(item.get('include_domains', []))}".lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
        if len(deduped) >= limit:
            break
    return deduped


def _build_bilibili_video_query_variants(query: str, mode: str) -> List[str]:
    safe_query = _sanitize_query_text(query)
    if not safe_query:
        return []
    topic = _resolve_role(None, safe_query)
    intents = _query_intents(safe_query)
    topic_terms = _topic_focus_terms(topic, video=True)

    variants = [
        safe_query,
        f"{safe_query} 教程",
        f"{safe_query} 课程",
        f"{safe_query} 实战",
    ]
    if intents["learning"]:
        variants.extend(
            [
                f"{safe_query} 入门",
                f"{safe_query} 学习路线",
                f"{safe_query} 系统课",
            ]
        )
    if intents["principle"]:
        variants.append(f"{safe_query} 原理")
    if intents["practice"]:
        variants.append(f"{safe_query} 项目实战")
    if topic_terms:
        variants.append(" ".join(topic_terms[:2]))
        variants.append(f"{safe_query} {' '.join(topic_terms[:2])}")
    if topic == "cybersec":
        variants.extend(
            [
                "网络安全 入门",
                "Web安全 OWASP",
                "渗透测试 实战",
                f"{safe_query} 网安",
            ]
        )
    if mode == "deep":
        variants.extend(
            [
                f"{safe_query} 系列课",
                f"{safe_query} 从入门到进阶",
            ]
        )

    deduped: List[str] = []
    seen: set[str] = set()
    for item in variants:
        normalized = _sanitize_query_text(item)
        if not normalized:
            continue
        key = normalized.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(normalized)
    return deduped


def _build_deep_followup_variants(query: str, docs: List[SearchDoc], *, role: str) -> List[Dict[str, Any]]:
    safe_query = _sanitize_query_text(query)
    intents = _query_intents(safe_query)
    topic_terms = _topic_focus_terms(role)
    base_terms = set(_query_terms(safe_query, role))
    followup_terms: List[str] = []

    for doc in docs[:8]:
        text = f"{doc.title} {doc.snippet}"
        for token in re.findall(r"[A-Za-z][A-Za-z0-9+#.-]*|[\u4e00-\u9fff]{2,}", text):
            normalized = token.lower()
            if normalized in QUERY_STOPWORDS or normalized in base_terms or len(normalized) < 2:
                continue
            if topic_terms and not any(term.lower() in normalized or normalized in term.lower() for term in topic_terms):
                if len(followup_terms) >= 4:
                    continue
            if token not in followup_terms:
                followup_terms.append(token)
            if len(followup_terms) >= 6:
                break
        if len(followup_terms) >= 6:
            break

    focus = " ".join(followup_terms[:4]).strip()
    variants: List[Dict[str, Any]] = []
    if focus:
        variants.append({"query": f"{safe_query} {focus} 源码 实现 机制"})
    if intents["learning"]:
        variants.append({"query": f"{safe_query} 阅读顺序 官方文档 实战案例"})
    if intents["principle"]:
        variants.append({"query": f"{safe_query} 源码解析 底层实现 关键机制"})
    else:
        variants.append({"query": f"{safe_query} 关键机制 工程实践 取舍"})
    variants.append({"query": f"{safe_query} 踩坑 误区 最佳实践"})
    variants.append(
        {
            "query": f"{safe_query} survey paper github",
            "include_domains": ["arxiv.org", "github.com", "stackoverflow.com", "juejin.cn", "cnblogs.com"],
        }
    )

    deduped: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for item in variants:
        item_query = _sanitize_query_text(item.get("query", ""))
        if not item_query:
            continue
        item = {**item, "query": item_query}
        key = f"{item_query}|{','.join(item.get('include_domains', []))}".lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
    return deduped


def _build_video_query_variants(query: str, mode: str) -> List[Dict[str, Any]]:
    safe_query = _sanitize_query_text(query)
    topic = _resolve_role(None, safe_query)
    intents = _query_intents(safe_query)
    topic_terms = _topic_focus_terms(topic, video=True)
    variants: List[Dict[str, Any]] = []

    variants.extend(
        [
            {"query": f"{safe_query} 视频 教程 课程 讲解"},
            {"query": f"{safe_query} 学习路线 课程 视频 推荐"},
            {"query": f"{safe_query} video tutorial course"},
        ]
    )
    if topic == "cybersec":
        variants.extend(
            [
                {"query": "网络安全 入门 学习路线 视频 教程"},
                {"query": "Web安全 OWASP 入门 视频 课程"},
                {"query": "渗透测试 TryHackMe HackTheBox 视频 教程"},
                {"query": "网络安全 实战课程 公开视频"},
                {"query": "渗透测试 OWASP 漏洞挖掘 公开课"},
            ]
        )
    if topic_terms:
        variants.append({"query": f"{' '.join(topic_terms[:4])} 视频 教程 课程"})
    variants.extend(
        [
            {"query": f"{safe_query} 视频"},
            {"query": f"{safe_query} 教程 讲解 视频"},
            {"query": f"{safe_query} 实战 课程 视频"},
            {"query": f"{safe_query} course lesson lecture"},
        ]
    )
    if topic_terms:
        variants.append({"query": f"{safe_query} {' '.join(topic_terms[:4])} 视频"})
    if intents["learning"]:
        variants.append({"query": f"{safe_query} 入门 学习路线 视频"})
        variants.append({"query": f"{safe_query} 入门 课程 教程 视频"})
    if intents["principle"]:
        variants.append({"query": f"{safe_query} 原理 机制 讲解 视频"})
    if intents["compare"]:
        variants.append({"query": f"{safe_query} 区别 对比 视频"})
    if intents["debug"]:
        variants.append({"query": f"{safe_query} 排查 修复 视频"})
    if topic == "cybersec":
        variants.extend(
            [
                {"query": f"{safe_query} 网络安全 Web安全 教程 视频"},
                {"query": f"{safe_query} OWASP TryHackMe HackTheBox 视频"},
                {"query": f"{safe_query} web security tutorial video"},
                {"query": f"{safe_query} penetration testing course video"},
                {"query": f"{safe_query} 漏洞挖掘 公开课 视频"},
                {"query": f"{safe_query} 网络安全 实战课程"},
            ]
        )
    if mode == "deep":
        variants.append({"query": f"{safe_query} 深入 系列课 视频"})

    platform_queries = [
        ("bilibili 教程", ["bilibili.com"]),
        ("youtube tutorial", ["youtube.com", "youtu.be"]),
        ("51cto 网络安全课程", ["edu.51cto.com"]),
        ("imooc 课程", ["imooc.com"]),
        ("中国大学MOOC 课程", ["icourse163.org", "study.163.com", "open.163.com"]),
        ("xuetangx 课程", ["xuetangx.com"]),
        ("woniuxy 网络安全课程", ["woniuxy.com"]),
        ("ichunqiu 网络安全课程", ["ichunqiu.com"]),
        ("coursera course", ["coursera.org"]),
        ("udemy course", ["udemy.com"]),
        ("edx course", ["edx.org"]),
        ("frontendmasters course", ["frontendmasters.com"]),
        ("pluralsight course", ["pluralsight.com"]),
    ]
    for query_suffix, group in platform_queries:
        variants.append({"query": f"{safe_query} {query_suffix}", "include_domains": group})
    for group in VIDEO_PLATFORM_GROUPS:
        variants.append({"query": f"{safe_query} 视频 课程", "include_domains": group})

    deduped: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for item in variants:
        item_query = _sanitize_query_text(item.get("query", ""))
        if not item_query:
            continue
        item = {**item, "query": item_query}
        key = f"{item_query}|{','.join(item.get('include_domains', []))}".lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
        limit = 14 if mode == "fast" else 24 if mode == "interview" else 32 if mode == "deep" else 18
        if len(deduped) >= limit:
            break
    return deduped
