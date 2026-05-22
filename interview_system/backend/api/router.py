from __future__ import annotations

from fastapi import APIRouter, HTTPException

from interview_system.backend.api.schemas import (
    EndInterviewAssistantRequest,
    EndInterviewAssistantResponse,
    InterviewAssistantHistoryResponse,
    NextInterviewQuestionRequest,
    NextInterviewQuestionResponse,
    StartInterviewAssistantRequest,
    StartInterviewAssistantResponse,
    SubmitInterviewAnswerRequest,
    SubmitInterviewAnswerResponse,
)
from interview_system.backend.services.runtime import get_interview_assistant_service


router = APIRouter(prefix="/api/interview-assistant", tags=["interview-assistant"])


@router.post("/start", response_model=StartInterviewAssistantResponse)
def start_interview_assistant(payload: StartInterviewAssistantRequest) -> StartInterviewAssistantResponse:
    service = get_interview_assistant_service()
    try:
        session, first_question = service.start_session(
            role=payload.role,
            preferred_types=payload.preferred_types,
            preferred_topics=payload.preferred_topics,
            difficulty_strategy=payload.difficulty_strategy,
            opening_query=payload.opening_query,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return StartInterviewAssistantResponse(session_id=session.session_id, first_question=first_question)


@router.post("/next", response_model=NextInterviewQuestionResponse)
def next_interview_question(payload: NextInterviewQuestionRequest) -> NextInterviewQuestionResponse:
    service = get_interview_assistant_service()
    try:
        question = service.get_next_question(payload.session_id, query_hint=payload.query_hint)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return NextInterviewQuestionResponse(next_question=question)


@router.post("/answer", response_model=SubmitInterviewAnswerResponse)
def answer_interview_question(payload: SubmitInterviewAnswerRequest) -> SubmitInterviewAnswerResponse:
    service = get_interview_assistant_service()
    try:
        result = service.submit_answer(payload.session_id, payload.answer)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return SubmitInterviewAnswerResponse(**result)


@router.get("/history/{session_id}", response_model=InterviewAssistantHistoryResponse)
def interview_assistant_history(session_id: str) -> InterviewAssistantHistoryResponse:
    service = get_interview_assistant_service()
    try:
        session = service.get_history(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return InterviewAssistantHistoryResponse(session=session)


@router.post("/end", response_model=EndInterviewAssistantResponse)
def end_interview_assistant(payload: EndInterviewAssistantRequest) -> EndInterviewAssistantResponse:
    service = get_interview_assistant_service()
    try:
        summary = service.end_session(payload.session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    payload_dict = summary.model_dump(mode="json")
    return EndInterviewAssistantResponse(
        interview_summary=payload_dict,
        weakness_tags=payload_dict.get("weakness_tags", []),
        recommended_topics=payload_dict.get("recommended_topics", []),
        recommended_questions=payload_dict.get("recommended_questions", []),
    )
