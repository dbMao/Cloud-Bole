from __future__ import annotations

import math
import os
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

from openai import OpenAI

from backend.config import PROJECT_ROOT
from interview_system.backend.retrieval.loader import (
    InterviewDataset,
    InterviewQuestionRecord,
    clean_text,
    extract_terms,
    normalize_search_text,
)


def normalize_base_url(base_url: str) -> str:
    normalized = base_url.strip().rstrip("/")
    for suffix in ("/embedding", "/embeddings"):
        if normalized.endswith(suffix):
            return normalized[: -len(suffix)]
    return normalized


def first_non_empty_env(*names: str, default: str = "") -> str:
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return default


@dataclass(slots=True)
class SearchFilters:
    role: str | None = None
    question_type: str | None = None
    topics: tuple[str, ...] = ()
    difficulties: tuple[str, ...] = ()
    exclude_ids: set[str] = field(default_factory=set)

    @classmethod
    def from_raw(
        cls,
        *,
        role: str | None = None,
        question_type: str | None = None,
        topic: str | list[str] | tuple[str, ...] | None = None,
        difficulty: str | list[str] | tuple[str, ...] | None = None,
        exclude_ids: list[str] | set[str] | tuple[str, ...] | None = None,
    ) -> "SearchFilters":
        topics = topic if isinstance(topic, (list, tuple, set)) else ([topic] if topic else [])
        difficulties = difficulty if isinstance(difficulty, (list, tuple, set)) else ([difficulty] if difficulty else [])
        return cls(
            role=clean_text(role) or None,
            question_type=clean_text(question_type) or None,
            topics=tuple(clean_text(item).lower() for item in topics if clean_text(item)),
            difficulties=tuple(clean_text(item).lower() for item in difficulties if clean_text(item)),
            exclude_ids={clean_text(item) for item in (exclude_ids or []) if clean_text(item)},
        )

    def matches(self, record: InterviewQuestionRecord) -> bool:
        if self.role and record.role != self.role:
            return False
        if self.question_type and record.type != self.question_type:
            return False
        if self.topics and record.topic not in self.topics:
            return False
        if self.difficulties and record.difficulty not in self.difficulties:
            return False
        if record.id in self.exclude_ids:
            return False
        return True


@dataclass(slots=True)
class SearchResult:
    record: InterviewQuestionRecord
    score: float
    keyword_score: float = 0.0
    vector_score: float = 0.0
    source: str = "keyword"


class QueryEmbedder:
    def __init__(self) -> None:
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
        self.base_url = normalize_base_url(base_url)
        self.api_key = api_key
        self.model_name = model_name
        self._cache: dict[str, list[float]] = {}

    @cached_property
    def client(self) -> OpenAI | None:
        if not self.api_key or not self.model_name:
            return None
        return OpenAI(base_url=self.base_url, api_key=self.api_key)

    @property
    def available(self) -> bool:
        return self.client is not None

    def embed_query(self, query: str) -> list[float]:
        cleaned_query = clean_text(query)
        if not cleaned_query:
            return []
        if cleaned_query in self._cache:
            return self._cache[cleaned_query]
        if self.client is None:
            raise RuntimeError("embedding client is not configured")
        response = self.client.embeddings.create(model=self.model_name, input=[cleaned_query])
        vector = [float(value) for value in response.data[0].embedding]
        self._cache[cleaned_query] = vector
        return vector


class InterviewRetriever:
    def __init__(self, dataset: InterviewDataset, embedder: QueryEmbedder | None = None) -> None:
        self.dataset = dataset
        self.embedder = embedder or QueryEmbedder()

    def filtered_records(self, filters: SearchFilters | None = None) -> list[InterviewQuestionRecord]:
        if filters is None:
            return list(self.dataset.records)
        return [record for record in self.dataset.records if filters.matches(record)]

    def keyword_search(
        self,
        query: str,
        filters: SearchFilters | None = None,
        top_k: int = 10,
    ) -> list[SearchResult]:
        candidates = self.filtered_records(filters)
        if not candidates:
            return []

        normalized_query = normalize_search_text(query)
        terms = extract_terms(query)
        results: list[SearchResult] = []
        for record in candidates:
            score = 0.0
            if normalized_query and normalized_query in record.search_blob:
                score += 8.0
            for term in terms:
                if term in record.search_blob:
                    score += 2.0
                if term == record.topic:
                    score += 1.5
                if term == record.difficulty:
                    score += 0.5
                if term in {tag.lower() for tag in record.tags}:
                    score += 1.0
            if score <= 0:
                continue
            results.append(
                SearchResult(
                    record=record,
                    score=score,
                    keyword_score=score,
                    vector_score=0.0,
                    source="keyword",
                )
            )
        results.sort(key=lambda item: (-item.score, item.record.id))
        return results[:top_k]

    def vector_search(
        self,
        query: str,
        filters: SearchFilters | None = None,
        top_k: int = 10,
    ) -> list[SearchResult]:
        candidates = [record for record in self.filtered_records(filters) if record.embedding and record.embedding_norm > 0]
        if not candidates:
            return []
        query_vector = self.embedder.embed_query(query)
        if not query_vector:
            return []
        query_norm = math.sqrt(sum(value * value for value in query_vector))
        if query_norm <= 0:
            return []

        results: list[SearchResult] = []
        for record in candidates:
            dot = sum(left * right for left, right in zip(query_vector, record.embedding, strict=False))
            similarity = dot / (query_norm * record.embedding_norm)
            results.append(
                SearchResult(
                    record=record,
                    score=similarity,
                    keyword_score=0.0,
                    vector_score=similarity,
                    source="vector",
                )
            )
        results.sort(key=lambda item: (-item.score, item.record.id))
        return results[:top_k]

    def hybrid_search(
        self,
        query: str,
        filters: SearchFilters | None = None,
        top_k: int = 10,
    ) -> list[SearchResult]:
        keyword_results = self.keyword_search(query, filters=filters, top_k=max(12, top_k * 4))
        try:
            vector_results = self.vector_search(query, filters=filters, top_k=max(12, top_k * 4))
        except Exception:
            vector_results = []

        if not keyword_results and not vector_results:
            return []

        max_keyword = max((item.keyword_score for item in keyword_results), default=0.0)
        max_vector = max((item.vector_score for item in vector_results), default=0.0)
        combined: dict[str, SearchResult] = {}

        for item in keyword_results:
            combined[item.record.id] = SearchResult(
                record=item.record,
                score=0.0,
                keyword_score=item.keyword_score,
                vector_score=0.0,
                source="hybrid",
            )

        for item in vector_results:
            existing = combined.get(item.record.id)
            if existing is None:
                combined[item.record.id] = SearchResult(
                    record=item.record,
                    score=0.0,
                    keyword_score=0.0,
                    vector_score=item.vector_score,
                    source="hybrid",
                )
            else:
                existing.vector_score = max(existing.vector_score, item.vector_score)

        results: list[SearchResult] = []
        for item in combined.values():
            keyword_component = (item.keyword_score / max_keyword) if max_keyword > 0 else 0.0
            vector_component = (item.vector_score / max_vector) if max_vector > 0 else 0.0
            total = 0.45 * keyword_component + 0.55 * vector_component
            if normalize_search_text(query) and normalize_search_text(query) in item.record.search_blob:
                total += 0.05
            item.score = total
            results.append(item)

        results.sort(key=lambda item: (-item.score, -item.vector_score, -item.keyword_score, item.record.id))
        return results[:top_k]
