from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from interview_system.backend.interview.models import QuestionSnapshot


class StartInterviewAssistantRequest(BaseModel):
    role: str = Field(..., description="岗位方向，仅支持 java / cpp / php")
    preferred_types: list[str] = Field(default_factory=list)
    preferred_topics: list[str] = Field(default_factory=list)
    difficulty_strategy: str = Field(default="adaptive")
    opening_query: str = Field(default="")

    @field_validator("role")
    @classmethod
    def normalize_role(cls, value: str) -> str:
        cleaned = str(value or "").strip().lower()
        if cleaned not in {"java", "cpp", "php"}:
            raise ValueError("role must be one of: java, cpp, php")
        return cleaned


class StartInterviewAssistantResponse(BaseModel):
    session_id: str
    first_question: QuestionSnapshot


class NextInterviewQuestionRequest(BaseModel):
    session_id: str
    query_hint: str = Field(default="")


class NextInterviewQuestionResponse(BaseModel):
    next_question: QuestionSnapshot


class SubmitInterviewAnswerRequest(BaseModel):
    session_id: str
    answer: str

    @field_validator("answer")
    @classmethod
    def validate_answer(cls, value: str) -> str:
        cleaned = str(value or "").strip()
        if not cleaned:
            raise ValueError("answer cannot be empty")
        return cleaned


class SubmitInterviewAnswerResponse(BaseModel):
    evaluation: dict[str, Any]
    should_follow_up: bool
    follow_up_question: str | None = None
    follow_up_type: str | None = None
    weakness_tags: list[str] = Field(default_factory=list)
    next_suggestion: str
    current_question_id: str


class InterviewAssistantHistoryResponse(BaseModel):
    session: dict[str, Any]

    model_config = ConfigDict(extra="ignore")


class EndInterviewAssistantRequest(BaseModel):
    session_id: str


class EndInterviewAssistantResponse(BaseModel):
    interview_summary: dict[str, Any]
    weakness_tags: list[str]
    recommended_topics: list[str]
    recommended_questions: list[dict[str, Any]]
