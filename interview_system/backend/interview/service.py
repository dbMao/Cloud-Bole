from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from interview_system.backend.interview.evaluator import RuleBasedAnswerEvaluator
from interview_system.backend.interview.follow_up import FollowUpRuleEngine
from interview_system.backend.interview.models import (
    InterviewSession,
    InterviewSummary,
    InterviewTurnRecord,
    QuestionSnapshot,
)
from interview_system.backend.retrieval.loader import InterviewQuestionRecord, normalize_topic
from interview_system.backend.retrieval.search import InterviewRetriever, SearchFilters
from interview_system.backend.storage.session_store import InterviewSessionStore


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class InterviewAssistantService:
    def __init__(
        self,
        retriever: InterviewRetriever,
        store: InterviewSessionStore,
        evaluator: RuleBasedAnswerEvaluator | None = None,
        follow_up_engine: FollowUpRuleEngine | None = None,
    ) -> None:
        self.retriever = retriever
        self.store = store
        self.evaluator = evaluator or RuleBasedAnswerEvaluator()
        self.follow_up_engine = follow_up_engine or FollowUpRuleEngine(max_depth=2)

    def start_session(
        self,
        *,
        role: str,
        preferred_types: list[str] | None = None,
        preferred_topics: list[str] | None = None,
        difficulty_strategy: str = "adaptive",
        opening_query: str = "",
    ) -> tuple[InterviewSession, QuestionSnapshot]:
        normalized_role = role.strip().lower()
        if normalized_role not in self.retriever.dataset.metadata["roles"]:
            raise ValueError(f"unsupported role: {role}")

        target_types = [
            item
            for item in (preferred_types or ["technical", "scenario", "behavioral"])
            if item in {"technical", "scenario", "behavioral"}
        ]
        if not target_types:
            target_types = ["technical", "scenario", "behavioral"]

        session = InterviewSession(
            session_id=uuid4().hex,
            role=normalized_role,
            target_types=target_types,
            preferred_topics=[normalize_topic(topic) for topic in (preferred_topics or []) if topic],
            difficulty_strategy=difficulty_strategy or "adaptive",
            created_at=utc_now(),
            updated_at=utc_now(),
        )
        self.store.save(session)
        first_question = self.get_next_question(session.session_id, query_hint=opening_query)
        refreshed = self.require_session(session.session_id)
        return refreshed, first_question

    def require_session(self, session_id: str) -> InterviewSession:
        session = self.store.get(session_id)
        if session is None:
            raise ValueError(f"session not found: {session_id}")
        return session

    def get_next_question(self, session_id: str, query_hint: str = "") -> QuestionSnapshot:
        session = self.require_session(session_id)
        if session.ended_at:
            raise ValueError("session has already ended")

        if session.awaiting_answer and session.current_question_id and session.current_prompt_text:
            record = self.retriever.dataset.by_id[session.current_question_id]
            snapshot = record.to_question_snapshot()
            snapshot["question"] = session.current_prompt_text
            snapshot["prompt_kind"] = session.current_prompt_kind
            snapshot["follow_up_depth"] = session.follow_up_depth
            return QuestionSnapshot(**snapshot)

        record = self._select_next_question(session, query_hint=query_hint)
        if record is None:
            raise ValueError("no candidate question available")

        if record.id not in session.asked_question_ids:
            session.asked_question_ids.append(record.id)
        session.current_question_id = record.id
        session.current_prompt_kind = "question"
        session.current_prompt_text = record.question
        session.awaiting_answer = True
        session.follow_up_depth = 0
        session.pending_follow_up = None
        session.updated_at = utc_now()
        session.last_context = f"{record.type}/{record.topic}/{record.difficulty}"
        self.store.save(session)
        return QuestionSnapshot(**record.to_question_snapshot(), prompt_kind="question", follow_up_depth=0)

    def submit_answer(self, session_id: str, answer_text: str) -> dict[str, Any]:
        session = self.require_session(session_id)
        if session.ended_at:
            raise ValueError("session has already ended")
        if not session.current_question_id or not session.current_prompt_text:
            raise ValueError("there is no active question to answer")

        record = self.retriever.dataset.by_id.get(session.current_question_id)
        if record is None:
            raise ValueError(f"question not found: {session.current_question_id}")

        evaluation = self.evaluator.evaluate(record, answer_text)
        turn = InterviewTurnRecord(
            question_id=record.id,
            question_text=session.current_prompt_text,
            type=record.type,
            topic=record.topic,
            difficulty=record.difficulty,
            user_answer=answer_text.strip(),
            evaluation=evaluation,
            score=evaluation.score,
            timestamp=utc_now(),
            prompt_kind=session.current_prompt_kind,
        )
        session.turn_count += 1
        session.history.append(turn)
        if record.topic not in session.answered_topics:
            session.answered_topics.append(record.topic)

        weakness_tags = self._update_weakness_profile(session, record, evaluation)
        follow_up = self.follow_up_engine.generate(
            question=record,
            evaluation=evaluation,
            user_answer=answer_text,
            session=session,
        )

        if follow_up is not None and not self._should_cut_to_new_question(session):
            session.pending_follow_up = follow_up
            session.current_prompt_kind = "follow_up"
            session.current_prompt_text = follow_up.question
            session.awaiting_answer = True
            session.follow_up_depth = follow_up.depth
            session.follow_up_chain.append(follow_up)
            turn.follow_up_question = follow_up.question
            next_suggestion = f"继续围绕 {record.topic} 追问，优先补齐 {', '.join(follow_up.based_on[:2]) or record.topic}。"
        else:
            session.pending_follow_up = None
            session.current_prompt_kind = "question"
            session.current_prompt_text = None
            session.awaiting_answer = False
            session.follow_up_depth = 0
            next_suggestion = self._build_next_suggestion(record, evaluation, session)

        session.current_recommended_difficulty = evaluation.suggested_next_difficulty
        session.updated_at = utc_now()
        session.last_context = f"{record.question} | {evaluation.brief}"
        session.session_summary = self._build_session_summary(session)
        self.store.save(session)

        return {
            "evaluation": evaluation.model_dump(mode="json"),
            "should_follow_up": follow_up is not None and session.awaiting_answer,
            "follow_up_question": session.current_prompt_text if session.current_prompt_kind == "follow_up" else None,
            "follow_up_type": follow_up.type if follow_up is not None and session.awaiting_answer else None,
            "weakness_tags": weakness_tags,
            "next_suggestion": next_suggestion,
            "current_question_id": session.current_question_id,
        }

    def end_session(self, session_id: str) -> InterviewSummary:
        session = self.require_session(session_id)
        summary = self._build_end_summary(session)
        session.ended_at = utc_now()
        session.awaiting_answer = False
        session.pending_follow_up = None
        session.current_prompt_text = None
        session.updated_at = utc_now()
        session.session_summary = summary.session_summary
        self.store.save(session)
        return summary

    def get_history(self, session_id: str) -> dict[str, Any]:
        session = self.require_session(session_id)
        return session.model_dump(mode="json")

    def _select_next_question(self, session: InterviewSession, query_hint: str = "") -> InterviewQuestionRecord | None:
        target_type = self._select_target_type(session)
        difficulty_candidates = self._difficulty_candidates(session)
        preferred_topics = self._topic_preferences(session)
        query = " ".join(
            part
            for part in [
                query_hint.strip(),
                session.role,
                target_type,
                *preferred_topics[:3],
                *session.weakness_tags[:3],
            ]
            if part
        ).strip()

        for difficulty in difficulty_candidates:
            filters = SearchFilters.from_raw(
                role=session.role,
                question_type=target_type,
                topic=preferred_topics or None,
                difficulty=difficulty,
                exclude_ids=session.asked_question_ids,
            )
            results = self.retriever.hybrid_search(query or f"{session.role} {target_type}", filters=filters, top_k=18)
            candidate = self._choose_diverse_result(results, session)
            if candidate is not None:
                return candidate

        fallback_filters = SearchFilters.from_raw(
            role=session.role,
            question_type=target_type,
            exclude_ids=session.asked_question_ids,
        )
        fallback_results = self.retriever.hybrid_search(query or f"{session.role} {target_type}", filters=fallback_filters, top_k=18)
        candidate = self._choose_diverse_result(fallback_results, session)
        if candidate is not None:
            return candidate

        all_filters = SearchFilters.from_raw(role=session.role, exclude_ids=session.asked_question_ids)
        all_results = self.retriever.hybrid_search(query or session.role, filters=all_filters, top_k=18)
        return self._choose_diverse_result(all_results, session)

    def _select_target_type(self, session: InterviewSession) -> str:
        asked_records = [self.retriever.dataset.by_id[item_id] for item_id in session.asked_question_ids if item_id in self.retriever.dataset.by_id]
        counts = Counter(record.type for record in asked_records)
        weighted: list[tuple[float, str]] = []
        for question_type in session.target_types:
            penalty = 0.3 if question_type == "behavioral" else 0.0
            weighted.append((counts.get(question_type, 0) + penalty, question_type))
        weighted.sort(key=lambda item: (item[0], item[1]))
        return weighted[0][1]

    def _difficulty_candidates(self, session: InterviewSession) -> list[str]:
        if session.difficulty_strategy == "fixed":
            return [session.current_recommended_difficulty]

        recent_scores = [turn.score for turn in session.history[-3:]]
        if len(recent_scores) >= 2 and all(score < 45 for score in recent_scores[-2:]):
            return ["easy", "medium", "hard"]
        average = sum(recent_scores) / len(recent_scores) if recent_scores else 60
        if average < 45:
            return ["easy", "medium", "hard"]
        if average < 75:
            return ["medium", "easy", "hard"]
        return ["hard", "medium", "easy"]

    def _topic_preferences(self, session: InterviewSession) -> list[str]:
        candidate_topics: list[str] = []
        candidate_topics.extend(topic for topic in session.preferred_topics if topic)
        candidate_topics.extend(topic for topic in session.weakness_tags if topic in self.retriever.dataset.metadata["topics"])
        recent_topics = [turn.topic for turn in session.history[-2:]]
        if len(recent_topics) >= 2 and recent_topics[-1] == recent_topics[-2]:
            candidate_topics = [topic for topic in candidate_topics if topic != recent_topics[-1]]
        seen: set[str] = set()
        ordered: list[str] = []
        for topic in candidate_topics:
            if topic not in seen:
                seen.add(topic)
                ordered.append(topic)
        return ordered

    def _choose_diverse_result(self, results: list[Any], session: InterviewSession) -> InterviewQuestionRecord | None:
        if not results:
            return None
        recent_topics = [turn.topic for turn in session.history[-2:]]
        weak_topics = set(session.weakness_tags[:4])
        for result in results:
            record = result.record
            if len(recent_topics) >= 2 and recent_topics[-1] == recent_topics[-2] == record.topic and record.topic not in weak_topics:
                continue
            return record
        return results[0].record

    def _update_weakness_profile(
        self,
        session: InterviewSession,
        record: InterviewQuestionRecord,
        evaluation: Any,
    ) -> list[str]:
        if evaluation.level in {"weak", "fair"}:
            session.weakness_profile[record.topic] = session.weakness_profile.get(record.topic, 0) + 1
            for point in evaluation.missing_points[:3]:
                session.weakness_profile[point] = session.weakness_profile.get(point, 0) + 1
        session.weakness_tags = [
            key
            for key, _value in sorted(
                session.weakness_profile.items(),
                key=lambda item: (-item[1], item[0]),
            )[:8]
        ]
        return list(session.weakness_tags)

    def _should_cut_to_new_question(self, session: InterviewSession) -> bool:
        if session.follow_up_depth >= self.follow_up_engine.max_depth:
            return True
        recent_scores = [turn.score for turn in session.history[-2:]]
        return len(recent_scores) >= 2 and all(score < 45 for score in recent_scores)

    def _build_next_suggestion(
        self,
        record: InterviewQuestionRecord,
        evaluation: Any,
        session: InterviewSession,
    ) -> str:
        target_type = self._select_target_type(session)
        if evaluation.level in {"weak", "fair"}:
            return f"下一题建议先回到 {target_type}，并把难度控制在 {evaluation.suggested_next_difficulty}，优先避开刚才没答稳的 {record.topic}。"
        return f"下一题可以继续覆盖 {target_type}，并适当提升到 {evaluation.suggested_next_difficulty} 难度。"

    def _build_session_summary(self, session: InterviewSession) -> str:
        weak = "、".join(session.weakness_tags[:4]) or "暂无明显薄弱点"
        recent_topics = "、".join(turn.topic for turn in session.history[-3:]) or "尚未开始"
        return f"已进行 {session.turn_count} 轮回答，最近覆盖 topic：{recent_topics}。当前薄弱点：{weak}。"

    def _build_end_summary(self, session: InterviewSession) -> InterviewSummary:
        base_records = [
            self.retriever.dataset.by_id[item_id]
            for item_id in session.asked_question_ids
            if item_id in self.retriever.dataset.by_id
        ]
        type_distribution = dict(Counter(record.type for record in base_records))
        recommended_topics = session.weakness_tags[:5] or session.preferred_topics[:5]

        recommended_questions: list[dict[str, Any]] = []
        if recommended_topics:
            filters = SearchFilters.from_raw(
                role=session.role,
                topic=recommended_topics,
                exclude_ids=session.asked_question_ids,
            )
            for result in self.retriever.hybrid_search(" ".join(recommended_topics), filters=filters, top_k=5):
                recommended_questions.append(result.record.to_question_snapshot())

        session_summary = self._build_session_summary(session)
        return InterviewSummary(
            session_id=session.session_id,
            total_questions=len(session.asked_question_ids),
            total_turns=session.turn_count,
            type_distribution=type_distribution,
            weakness_tags=list(session.weakness_tags),
            recommended_topics=recommended_topics,
            recommended_questions=recommended_questions,
            session_summary=session_summary,
        )
