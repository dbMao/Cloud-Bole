from __future__ import annotations

import re
from typing import TYPE_CHECKING

from interview_system.backend.interview.models import AnswerEvaluation
from interview_system.backend.retrieval.loader import clean_text, extract_terms

if TYPE_CHECKING:
    from interview_system.backend.retrieval.loader import InterviewQuestionRecord


UNCERTAINTY_MARKERS = ("不知道", "不太清楚", "没了解", "忘了", "记不清", "不会", "不确定")
SCENARIO_MARKERS = ("先", "然后", "最后", "排查", "定位", "监控", "日志", "指标", "数据库", "缓存", "降级", "限流")
BEHAVIORAL_MARKERS = ("s", "t", "a", "r", "背景", "任务", "行动", "结果", "复盘")
DEEPEN_MARKERS = ("原理", "区别", "边界", "为什么", "取舍", "适用", "实现", "线程", "锁", "事务")


def _normalized(text: str) -> str:
    lowered = clean_text(text).lower()
    return re.sub(r"\s+", "", lowered)


def _contains_term(answer_text: str, point: str) -> bool:
    answer_compact = _normalized(answer_text)
    point_compact = _normalized(point)
    if not point_compact:
        return False
    if point_compact in answer_compact:
        return True
    terms = [term for term in extract_terms(point) if len(term) >= 2]
    if not terms:
        return False
    hit_count = sum(1 for term in terms if _normalized(term) in answer_compact)
    required = max(1, len(terms) // 2)
    return hit_count >= required


class RuleBasedAnswerEvaluator:
    def evaluate(
        self,
        question: "InterviewQuestionRecord",
        answer_text: str,
    ) -> AnswerEvaluation:
        cleaned_answer = clean_text(answer_text)
        if not cleaned_answer:
            return AnswerEvaluation(
                level="weak",
                score=0,
                brief="没有给出有效回答，当前轮需要先把基础结论说清楚。",
                hit_points=[],
                missing_points=list(question.key_points[:3]),
                should_follow_up=True,
                suggested_next_difficulty="easy",
            )

        key_points = question.key_points or question.tags or [question.topic]
        hit_points = [point for point in key_points if _contains_term(cleaned_answer, point)]
        missing_points = [point for point in key_points if point not in hit_points][:4]

        score = 25
        answer_length = len(cleaned_answer)
        if answer_length >= 20:
            score += 8
        if answer_length >= 60:
            score += 10
        if answer_length >= 120:
            score += 8

        if key_points:
            score += int(45 * (len(hit_points) / len(key_points)))
        elif answer_length >= 60:
            score += 10

        if any(marker in cleaned_answer for marker in UNCERTAINTY_MARKERS):
            score -= 18

        if question.type == "scenario" and any(marker in cleaned_answer for marker in SCENARIO_MARKERS):
            score += 8
        if question.type == "behavioral" and any(marker in cleaned_answer.lower() for marker in BEHAVIORAL_MARKERS):
            score += 8
        if question.type == "technical" and any(marker in cleaned_answer for marker in DEEPEN_MARKERS):
            score += 6

        if not hit_points and answer_length < 80:
            score -= 10

        score = max(0, min(score, 100))

        if score < 40:
            level = "weak"
        elif score < 65:
            level = "fair"
        elif score < 85:
            level = "good"
        else:
            level = "strong"

        if level == "weak":
            brief = "回答偏空泛，核心点没有站稳，建议先把关键结论和因果关系补齐。"
            suggested_next_difficulty = "easy"
        elif level == "fair":
            brief = "回答方向基本对，但覆盖面和细节还不够，适合继续追问补关键点。"
            suggested_next_difficulty = "medium"
        elif level == "good":
            brief = "回答已经比较完整，可以继续往原理、边界或场景取舍上深挖。"
            suggested_next_difficulty = "medium" if question.difficulty == "hard" else "hard"
        else:
            brief = "回答完整且有层次，可以上更难的题，或者直接切到实战场景。"
            suggested_next_difficulty = "hard"

        should_follow_up = bool(missing_points) or level in {"good", "strong"} or answer_length < 45

        return AnswerEvaluation(
            level=level,
            score=score,
            brief=brief,
            hit_points=hit_points[:4],
            missing_points=missing_points,
            should_follow_up=should_follow_up,
            suggested_next_difficulty=suggested_next_difficulty,
        )
