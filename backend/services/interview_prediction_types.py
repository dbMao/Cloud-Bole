from __future__ import annotations

import uuid
from copy import deepcopy
from typing import Any, Dict, List, Literal, TypedDict


ResumeSource = Literal["resume_library", "local_upload"]
PredictionDifficulty = Literal["easy", "medium", "hard"]
QuestionCategory = Literal["project", "skill", "internship", "risk", "behavioral"]

DEFAULT_PREDICTION_QUESTION_COUNT = 50
MIN_PREDICTION_QUESTION_COUNT = 10
MAX_PREDICTION_QUESTION_COUNT = 60


class ResumeAnalysisMetadata(TypedDict, total=False):
    filename: str
    uploadedAt: str
    pages: int
    contentType: str


class StructuredResumePayload(TypedDict, total=False):
    basicInfo: Dict[str, Any]
    education: List[Dict[str, Any]]
    internships: List[Dict[str, Any]]
    workExperiences: List[Dict[str, Any]]
    projects: List[Dict[str, Any]]
    campusExperiences: List[Dict[str, Any]]
    honors: List[Any]
    skills: List[Any]


class ResumeAnalysisInput(TypedDict, total=False):
    source: ResumeSource
    resumeId: str
    resumeTitle: str
    rawText: str
    jobDescription: str
    structuredResume: StructuredResumePayload
    targetRole: str
    metadata: ResumeAnalysisMetadata


class InterviewPredictionPlan(TypedDict):
    projectCount: int
    skillCount: int
    internshipCount: int
    riskCount: int
    behavioralCount: int


class ResumeAnalysisResult(TypedDict):
    profileSummary: str
    strengths: List[str]
    risks: List[str]
    coreTechStack: List[str]
    interviewPredictionPlan: InterviewPredictionPlan


class PredictedInterviewQuestion(TypedDict, total=False):
    id: str
    resumeId: str
    source: ResumeSource
    targetRole: str
    category: QuestionCategory
    difficulty: PredictionDifficulty
    question: str
    whyThisQuestion: str
    sourceSections: List[str]
    sourceEvidence: List[str]
    referenceAnswer: str
    bonusPoints: List[str]
    followUps: List[str]
    tags: List[str]


class ResumeInterviewPredictionSession(TypedDict):
    id: str
    resumeId: str
    source: ResumeSource
    resumeTitle: str
    targetRole: str
    analysis: ResumeAnalysisResult
    questions: List[PredictedInterviewQuestion]
    createdAt: str


class OcrBlock(TypedDict, total=False):
    page: int
    text: str
    confidence: float


class OcrExtractionResult(TypedDict, total=False):
    success: bool
    text: str
    pages: int
    blocks: List[OcrBlock]
    warnings: List[str]


class PredictionConfig(TypedDict):
    targetRole: str
    difficulty: PredictionDifficulty
    questionCount: int


def normalize_text(value: Any) -> str:
    return " ".join(str(value or "").split()).strip()


def normalize_multiline_text(value: Any) -> str:
    return str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()


def normalize_string_list(value: Any, *, limit: int = 12) -> List[str]:
    if isinstance(value, list):
        raw_items = value
    elif isinstance(value, str):
        raw_items = [part.strip() for part in value.replace("，", "\n").replace("；", "\n").replace(";", "\n").splitlines()]
    else:
        raw_items = []

    normalized: List[str] = []
    seen: set[str] = set()
    for item in raw_items:
        cleaned = normalize_text(item)
        if not cleaned:
            continue
        lowered = cleaned.casefold()
        if lowered in seen:
            continue
        seen.add(lowered)
        normalized.append(cleaned)
        if len(normalized) >= limit:
            break
    return normalized


def empty_prediction_plan() -> InterviewPredictionPlan:
    return {
        "projectCount": 0,
        "skillCount": 0,
        "internshipCount": 0,
        "riskCount": 0,
        "behavioralCount": 0,
    }


def build_empty_analysis_result() -> ResumeAnalysisResult:
    return {
        "profileSummary": "",
        "strengths": [],
        "risks": [],
        "coreTechStack": [],
        "interviewPredictionPlan": empty_prediction_plan(),
    }


def normalize_prediction_config(value: Dict[str, Any] | None) -> PredictionConfig:
    source = value or {}
    target_role = normalize_text(source.get("targetRole")) or "后端开发"
    difficulty = normalize_text(source.get("difficulty")).lower()
    if difficulty not in {"easy", "medium", "hard"}:
        difficulty = "medium"

    question_count = source.get("questionCount", DEFAULT_PREDICTION_QUESTION_COUNT)
    try:
        normalized_count = int(question_count)
    except (TypeError, ValueError):
        normalized_count = DEFAULT_PREDICTION_QUESTION_COUNT
    normalized_count = max(MIN_PREDICTION_QUESTION_COUNT, min(MAX_PREDICTION_QUESTION_COUNT, normalized_count))

    return {
        "targetRole": target_role,
        "difficulty": difficulty,  # type: ignore[typeddict-item]
        "questionCount": normalized_count,
    }


def normalize_resume_analysis_input(value: Dict[str, Any] | None) -> ResumeAnalysisInput:
    source = value or {}
    normalized_source = normalize_text(source.get("source"))
    if normalized_source not in {"resume_library", "local_upload"}:
        normalized_source = "resume_library"

    metadata_source = source.get("metadata") if isinstance(source.get("metadata"), dict) else {}
    structured_source = source.get("structuredResume") if isinstance(source.get("structuredResume"), dict) else {}

    normalized: ResumeAnalysisInput = {
        "source": normalized_source,  # type: ignore[typeddict-item]
        "resumeId": normalize_text(source.get("resumeId")),
        "resumeTitle": normalize_text(source.get("resumeTitle")) or "未命名简历",
        "rawText": normalize_multiline_text(source.get("rawText")),
        "jobDescription": normalize_multiline_text(source.get("jobDescription")),
        "structuredResume": {
            "basicInfo": deepcopy(structured_source.get("basicInfo") or {}),
            "education": deepcopy(structured_source.get("education") or []),
            "internships": deepcopy(structured_source.get("internships") or []),
            "workExperiences": deepcopy(structured_source.get("workExperiences") or []),
            "projects": deepcopy(structured_source.get("projects") or []),
            "campusExperiences": deepcopy(structured_source.get("campusExperiences") or []),
            "honors": deepcopy(structured_source.get("honors") or []),
            "skills": deepcopy(structured_source.get("skills") or []),
        },
        "targetRole": normalize_text(source.get("targetRole")),
        "metadata": {
            "filename": normalize_text(metadata_source.get("filename")),
            "uploadedAt": normalize_text(metadata_source.get("uploadedAt")),
            "contentType": normalize_text(metadata_source.get("contentType")),
        },
    }

    pages = metadata_source.get("pages")
    if isinstance(pages, int) and pages > 0:
        normalized["metadata"]["pages"] = pages  # type: ignore[index]

    return normalized


def normalize_analysis_result(value: Dict[str, Any] | None, *, fallback_question_count: int) -> ResumeAnalysisResult:
    source = value or {}
    plan_source = source.get("interviewPredictionPlan") if isinstance(source.get("interviewPredictionPlan"), dict) else {}
    normalized = build_empty_analysis_result()
    normalized["profileSummary"] = normalize_text(source.get("profileSummary"))
    normalized["strengths"] = normalize_string_list(source.get("strengths"), limit=8)
    normalized["risks"] = normalize_string_list(source.get("risks"), limit=8)
    normalized["coreTechStack"] = normalize_string_list(source.get("coreTechStack"), limit=12)

    total = 0
    for key in ("projectCount", "skillCount", "internshipCount", "riskCount", "behavioralCount"):
        try:
            count = int(plan_source.get(key, 0))
        except (TypeError, ValueError):
            count = 0
        normalized["interviewPredictionPlan"][key] = max(0, count)  # type: ignore[index]
        total += normalized["interviewPredictionPlan"][key]

    if total <= 0:
        normalized["interviewPredictionPlan"] = allocate_question_counts(fallback_question_count)

    return normalized


def normalize_questions(
    value: Any,
    *,
    resume_id: str,
    source: ResumeSource,
    target_role: str,
    difficulty: PredictionDifficulty,
    limit: int,
) -> List[PredictedInterviewQuestion]:
    if not isinstance(value, list):
        return []

    normalized: List[PredictedInterviewQuestion] = []
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            continue
        category = normalize_text(item.get("category")).lower()
        if category not in {"project", "skill", "internship", "risk", "behavioral"}:
            continue

        question = normalize_text(item.get("question"))
        why = normalize_text(item.get("whyThisQuestion"))
        answer = normalize_multiline_text(item.get("referenceAnswer"))
        if not question or not why or not answer:
            continue

        normalized.append(
            {
                "id": normalize_text(item.get("id")) or f"predict_q_{index}_{uuid.uuid4().hex[:8]}",
                "resumeId": resume_id,
                "source": source,
                "targetRole": target_role,
                "category": category,  # type: ignore[typeddict-item]
                "difficulty": difficulty,
                "question": question,
                "whyThisQuestion": why,
                "sourceSections": normalize_string_list(item.get("sourceSections"), limit=5),
                "sourceEvidence": normalize_string_list(item.get("sourceEvidence"), limit=6),
                "referenceAnswer": answer,
                "bonusPoints": normalize_string_list(item.get("bonusPoints"), limit=6),
                "followUps": normalize_string_list(item.get("followUps"), limit=6),
                "tags": normalize_string_list(item.get("tags"), limit=8),
            }
        )
        if len(normalized) >= limit:
            break
    return normalized


def allocate_question_counts(question_count: int) -> InterviewPredictionPlan:
    total = max(MIN_PREDICTION_QUESTION_COUNT, min(MAX_PREDICTION_QUESTION_COUNT, int(question_count)))
    project = max(2, round(total * 0.3))
    skill = max(2, round(total * 0.26))
    internship = max(2, round(total * 0.2))
    risk = max(1, round(total * 0.14))
    behavioral = max(1, total - project - skill - internship - risk)

    current_total = project + skill + internship + risk + behavioral
    if current_total < total:
        project += total - current_total
    elif current_total > total:
        project = max(1, project - (current_total - total))

    return {
        "projectCount": project,
        "skillCount": skill,
        "internshipCount": internship,
        "riskCount": risk,
        "behavioralCount": behavioral,
    }
