from __future__ import annotations

import json
import os
import sqlite3

from interview_system.backend.interview.models import InterviewSession


class InterviewSessionStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        parent = os.path.dirname(db_path)
        if parent:
            os.makedirs(parent, exist_ok=True)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS interview_assistant_session (
                    session_id TEXT PRIMARY KEY,
                    role TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    ended_at TEXT,
                    payload_json TEXT NOT NULL
                );
                """
            )

    def save(self, session: InterviewSession) -> None:
        payload = json.dumps(session.model_dump(mode="json"), ensure_ascii=False)
        status = "ended" if session.ended_at else "active"
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO interview_assistant_session (
                    session_id, role, status, created_at, updated_at, ended_at, payload_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    role=excluded.role,
                    status=excluded.status,
                    created_at=excluded.created_at,
                    updated_at=excluded.updated_at,
                    ended_at=excluded.ended_at,
                    payload_json=excluded.payload_json
                """,
                (
                    session.session_id,
                    session.role,
                    status,
                    session.created_at,
                    session.updated_at,
                    session.ended_at,
                    payload,
                ),
            )

    def get(self, session_id: str) -> InterviewSession | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT payload_json
                FROM interview_assistant_session
                WHERE session_id = ?
                """,
                (session_id,),
            ).fetchone()
        if not row:
            return None
        return InterviewSession.model_validate(json.loads(row["payload_json"]))

    def list_sessions(self, limit: int = 20) -> list[dict[str, str]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT session_id, role, status, created_at, updated_at, ended_at
                FROM interview_assistant_session
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]
