from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from interview_system.backend.interview.models import AnswerEvaluation, FollowUpPlan
from interview_system.backend.retrieval.loader import clean_text

if TYPE_CHECKING:
    from interview_system.backend.interview.models import InterviewSession
    from interview_system.backend.retrieval.loader import InterviewQuestionRecord


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _normalize_for_compare(text: str) -> str:
    return "".join(clean_text(text).lower().split())


class FollowUpRuleEngine:
    def __init__(self, max_depth: int = 2) -> None:
        self.max_depth = max_depth

    def generate(
        self,
        *,
        question: "InterviewQuestionRecord",
        evaluation: AnswerEvaluation,
        user_answer: str,
        session: "InterviewSession",
    ) -> FollowUpPlan | None:
        if session.follow_up_depth >= self.max_depth:
            return None
        if not evaluation.should_follow_up:
            return None

        used_questions = {
            _normalize_for_compare(plan.question)
            for plan in session.follow_up_chain
            if plan.question_id == question.id
        }
        curated = [
            item
            for item in question.follow_ups
            if _normalize_for_compare(item) not in used_questions
            and _normalize_for_compare(item) != _normalize_for_compare(question.question)
        ]
        answer_length = len(clean_text(user_answer))

        if evaluation.level == "weak" or answer_length < 40:
            focus = evaluation.missing_points[:1] or question.key_points[:1] or [question.topic]
            text = curated[0] if curated else self._clarify_prompt(question, focus[0])
            return FollowUpPlan(
                question_id=question.id,
                type="clarify",
                question=text,
                reason="上一轮回答偏概括，先要求候选人把关键概念和触发条件说具体。",
                based_on=focus,
                depth=session.follow_up_depth + 1,
                created_at=utc_now(),
            )

        if evaluation.missing_points:
            focus = evaluation.missing_points[:1]
            text = self._deepen_prompt(question, focus[0], curated)
            return FollowUpPlan(
                question_id=question.id,
                type="deepen",
                question=text,
                reason="回答方向基本对，但关键点有缺口，继续围绕缺失点深挖。",
                based_on=focus,
                depth=session.follow_up_depth + 1,
                created_at=utc_now(),
            )

        focus = question.key_points[:1] or [question.topic]
        text = self._scenario_prompt(question, curated)
        return FollowUpPlan(
            question_id=question.id,
            type="scenario",
            question=text,
            reason="基础回答已经站住，可以继续切到原理边界或线上场景取舍。",
            based_on=focus,
            depth=session.follow_up_depth + 1,
            created_at=utc_now(),
        )

    def _clarify_prompt(self, question: "InterviewQuestionRecord", focus: str) -> str:
        if question.type == "behavioral":
            return f"你刚才的表述还比较概括。请你结合一个真实经历，具体说说 {focus} 是怎么发生、你怎么处理、结果怎样的？"
        if question.type == "scenario":
            return f"你刚才提到了 {focus}，但排查链路还不够具体。请你把第一步到第三步会怎么查说清楚。"
        return f"你刚才提到了 {focus}，但还不够具体。请你把它为什么会出问题、在什么情况下会暴露出来说明白。"

    def _deepen_prompt(self, question: "InterviewQuestionRecord", focus: str, curated: list[str]) -> str:
        if curated:
            return curated[0]
        if question.type == "behavioral":
            return f"如果再回到那次经历，你会怎么把 {focus} 做得更好？具体会调整哪些动作？"
        if question.type == "scenario":
            return f"你刚才没有展开 {focus}。如果这个环节判断错了，后果会是什么，你会怎么兜底？"
        return f"你再展开一下 {focus}：它背后的原理、边界条件和常见误区分别是什么？"

    def _scenario_prompt(self, question: "InterviewQuestionRecord", curated: list[str]) -> str:
        if curated:
            return curated[0]
        if question.type == "behavioral":
            return "如果下次再遇到类似情况，你会怎么更早识别风险、提前和团队对齐？"
        if question.type == "scenario":
            return "如果你准备上线这个方案，你会重点盯哪些风险指标，为什么？"
        return f"如果把“{question.question}”放到真实线上系统里，你会先关注什么风险，为什么？"
