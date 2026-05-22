from __future__ import annotations

from copy import deepcopy
from typing import Annotated, Any, Sequence, TypedDict

from langchain_core.messages import AnyMessage, BaseMessage
from langgraph.graph.message import add_messages


ResumeData = dict[str, Any]


class ResumeAgentState(TypedDict, total=False):
    """Global LangGraph state for the resume editing agent."""

    messages: Annotated[list[AnyMessage], add_messages]
    resume_data: ResumeData
    target_jd: str


def create_empty_resume_data() -> ResumeData:
    """Create a minimal resume document skeleton."""

    return {
        "personal_info": {},
        "skills": [],
        "education": [],
        "work_experiences": [],
        "project_experiences": [],
    }


def ensure_resume_data(value: ResumeData | None) -> ResumeData:
    """Normalize any incoming resume payload into a mutable resume dict."""

    if not isinstance(value, dict):
        return create_empty_resume_data()

    normalized = deepcopy(value)
    normalized["personal_info"] = deepcopy(
        normalized.get("personal_info")
        or normalized.get("personalInfo")
        or {}
    )
    normalized["skills"] = deepcopy(normalized.get("skills") or [])
    normalized["education"] = deepcopy(normalized.get("education") or [])
    normalized["work_experiences"] = deepcopy(
        normalized.get("work_experiences")
        or normalized.get("workExperiences")
        or normalized.get("internships")
        or []
    )
    normalized["project_experiences"] = deepcopy(
        normalized.get("project_experiences")
        or normalized.get("projectExperiences")
        or normalized.get("projects")
        or []
    )
    return normalized


def create_initial_resume_state(
    *,
    messages: Sequence[BaseMessage] | None = None,
    resume_data: ResumeData | None = None,
    target_jd: str = "",
) -> ResumeAgentState:
    """Build a ready-to-use initial state object for the resume graph."""

    return {
        "messages": list(messages or []),
        "resume_data": ensure_resume_data(resume_data),
        "target_jd": str(target_jd or ""),
    }
