from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


QuestionType = Literal["technical", "scenario", "behavioral"]
Difficulty = Literal["easy", "medium", "hard"]
PromptKind = Literal["question", "follow_up"]
EvaluationLevel = Literal["weak", "fair", "good", "strong"]
FollowUpType = Literal["clarify", "deepen", "scenario"]


class QuestionSnapshot(BaseModel):
    id: str
    role: str
    type: QuestionType
    topic: str
    difficulty: Difficulty
    question: str
    tags: list[str] = Field(default_factory=list)
    prompt_kind: PromptKind = "question"
    follow_up_depth: int = 0

    model_config = ConfigDict(extra="ignore")


class AnswerEvaluation(BaseModel):
    level: EvaluationLevel
    score: int
    brief: str
    hit_points: list[str] = Field(default_factory=list)
    missing_points: list[str] = Field(default_factory=list)
    should_follow_up: bool
    suggested_next_difficulty: Difficulty

    model_config = ConfigDict(extra="ignore")


class FollowUpPlan(BaseModel):
    question_id: str
    type: FollowUpType
    question: str
    reason: str
    based_on: list[str] = Field(default_factory=list)
    depth: int = 1
    created_at: str

    model_config = ConfigDict(extra="ignore")


class InterviewTurnRecord(BaseModel):
    question_id: str
    question_text: str
    type: QuestionType
    topic: str
    difficulty: Difficulty
    user_answer: str
    evaluation: AnswerEvaluation
    follow_up_question: str | None = None
    score: int
    timestamp: str
    prompt_kind: PromptKind = "question"

    model_config = ConfigDict(extra="ignore")


class InterviewSession(BaseModel):
    session_id: str
    role: str
    target_types: list[QuestionType] = Field(default_factory=list)
    preferred_topics: list[str] = Field(default_factory=list)
    difficulty_strategy: str = "adaptive"
    asked_question_ids: list[str] = Field(default_factory=list)
    current_question_id: str | None = None
    current_prompt_kind: PromptKind = "question"
    current_prompt_text: str | None = None
    awaiting_answer: bool = False
    turn_count: int = 0
    follow_up_depth: int = 0
    history: list[InterviewTurnRecord] = Field(default_factory=list)
    weakness_tags: list[str] = Field(default_factory=list)
    weakness_profile: dict[str, int] = Field(default_factory=dict)
    answered_topics: list[str] = Field(default_factory=list)
    session_summary: str = ""
    last_context: str = ""
    pending_follow_up: FollowUpPlan | None = None
    follow_up_chain: list[FollowUpPlan] = Field(default_factory=list)
    current_recommended_difficulty: Difficulty = "medium"
    created_at: str
    updated_at: str
    ended_at: str | None = None

    model_config = ConfigDict(extra="ignore")


class InterviewSummary(BaseModel):
    session_id: str
    total_questions: int
    total_turns: int
    type_distribution: dict[str, int]
    weakness_tags: list[str]
    recommended_topics: list[str]
    recommended_questions: list[dict[str, Any]] = Field(default_factory=list)
    session_summary: str

    model_config = ConfigDict(extra="ignore")
