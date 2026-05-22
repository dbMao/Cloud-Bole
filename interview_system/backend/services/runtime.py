from __future__ import annotations

import os
from functools import lru_cache

from backend.config import PROJECT_ROOT
from interview_system.backend.interview.evaluator import RuleBasedAnswerEvaluator
from interview_system.backend.interview.follow_up import FollowUpRuleEngine
from interview_system.backend.interview.service import InterviewAssistantService
from interview_system.backend.retrieval.loader import InterviewDataLoader
from interview_system.backend.retrieval.search import InterviewRetriever, QueryEmbedder
from interview_system.backend.storage.session_store import InterviewSessionStore


DEFAULT_DB_PATH = PROJECT_ROOT / "interview_system" / "backend" / "storage" / "interview_assistant.sqlite3"


@lru_cache(maxsize=1)
def get_interview_assistant_service() -> InterviewAssistantService:
    dataset = InterviewDataLoader().load()
    retriever = InterviewRetriever(dataset=dataset, embedder=QueryEmbedder())
    db_path = os.getenv("INTERVIEW_ASSISTANT_DB_PATH", str(DEFAULT_DB_PATH)).strip() or str(DEFAULT_DB_PATH)
    store = InterviewSessionStore(db_path=db_path)
    store.init_db()
    return InterviewAssistantService(
        retriever=retriever,
        store=store,
        evaluator=RuleBasedAnswerEvaluator(),
        follow_up_engine=FollowUpRuleEngine(max_depth=2),
    )
