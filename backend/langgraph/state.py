from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class ChatMessage(TypedDict):
    role: str
    content: str


class ThinkingStep(TypedDict, total=False):
    step: str
    content: str
    turn: int
    score: float
    question: str
    action: str


class QuestionReview(TypedDict, total=False):
    question_id: str
    question: str
    user_answer: str
    score: float
    reason: str
    strength: str
    weakness: str
    suggestion: str
    turn: int
    question_turn: int


class Turn(TypedDict, total=False):
    role: str
    text: str
    source: str
    topic_id: str


class InterviewState(TypedDict, total=False):
    session_id: str
    opening_order: int
    role: str
    input_mode: str
    max_turns: int
    resume_text: str
    chat_history: List[ChatMessage]
    history: List[Turn]
    hard_score: float
    soft_score: float
    turn: int
    last_user_text: str
    last_ai_text: str
    last_ai_source: str
    current_question_id: str
    current_question: str
    current_standard_answer: str
    current_question_turns: int
    latest_score: float
    latest_evaluation_reason: str
    latest_thinking: List[ThinkingStep]
    thinking_history: List[ThinkingStep]
    question_reviews: List[QuestionReview]
    last_question_id: str
    asked_question_ids: List[str]
    retrieved_ids: List[str]
    metrics: Dict[str, Any]
    judge_notes: str
    followup_topic: str
    strengths: List[str]
    weaknesses: List[str]
    report: Optional[Dict[str, Any]]
