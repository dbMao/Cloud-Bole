from __future__ import annotations

from collections import Counter
import json
import os
import sqlite3
import uuid
from typing import Any, Dict, List, Optional

from backend.mysql_client import MySQLConfig
from backend.services.storage_mysql import MySQLInterviewStorage


class SQLiteInterviewStorage:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS interview_session (
                    id TEXT PRIMARY KEY,
                    role TEXT NOT NULL,
                    input_mode TEXT NOT NULL,
                    started_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    ended_at TEXT,
                    overall_score REAL
                );

                CREATE TABLE IF NOT EXISTS interview_turn (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    turn_index INTEGER NOT NULL,
                    speaker TEXT NOT NULL,
                    text TEXT NOT NULL,
                    source TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS interview_report (
                    session_id TEXT PRIMARY KEY,
                    hard_score REAL NOT NULL,
                    soft_score REAL NOT NULL,
                    overall_score REAL NOT NULL,
                    strengths_json TEXT NOT NULL,
                    weaknesses_json TEXT NOT NULL,
                    suggestions_json TEXT NOT NULL,
                    practice_plan_json TEXT NOT NULL,
                    raw_report_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS growth_snapshot (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    overall_score REAL NOT NULL,
                    hard_score REAL NOT NULL,
                    soft_score REAL NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def create_session(self, role: str, input_mode: str) -> str:
        session_id = uuid.uuid4().hex
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO interview_session (id, role, input_mode)
                VALUES (?, ?, ?)
                """,
                (session_id, role, input_mode),
            )
        return session_id

    def count_sessions(self, role: Optional[str] = None) -> int:
        query = "SELECT COUNT(*) AS total FROM interview_session"
        params: List[Any] = []
        if role:
            query += " WHERE role = ?"
            params.append(role)
        with self._connect() as conn:
            row = conn.execute(query, params).fetchone()
        return int(row["total"]) if row and row["total"] is not None else 0

    def add_turn(self, session_id: str, turn_index: int, speaker: str, text: str, source: str = "") -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO interview_turn (session_id, turn_index, speaker, text, source)
                VALUES (?, ?, ?, ?, ?)
                """,
                (session_id, turn_index, speaker, text, source),
            )

    def save_report(self, session_id: str, role: str, report: Dict[str, Any]) -> None:
        scores = report.get("scores", {})
        hard = float(scores.get("hard", 0))
        soft = float(scores.get("soft", 0))
        overall = float(scores.get("overall", 0))
        strengths = json.dumps(report.get("strengths", []), ensure_ascii=False)
        weaknesses = json.dumps(report.get("weaknesses", []), ensure_ascii=False)
        suggestions = json.dumps(report.get("suggestions", []), ensure_ascii=False)
        practice_plan = json.dumps(report.get("practice_plan", []), ensure_ascii=False)
        raw = json.dumps(report, ensure_ascii=False)

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO interview_report (
                    session_id, hard_score, soft_score, overall_score,
                    strengths_json, weaknesses_json, suggestions_json,
                    practice_plan_json, raw_report_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    hard_score=excluded.hard_score,
                    soft_score=excluded.soft_score,
                    overall_score=excluded.overall_score,
                    strengths_json=excluded.strengths_json,
                    weaknesses_json=excluded.weaknesses_json,
                    suggestions_json=excluded.suggestions_json,
                    practice_plan_json=excluded.practice_plan_json,
                    raw_report_json=excluded.raw_report_json
                """,
                (session_id, hard, soft, overall, strengths, weaknesses, suggestions, practice_plan, raw),
            )
            conn.execute(
                """
                UPDATE interview_session
                SET ended_at=CURRENT_TIMESTAMP, overall_score=?
                WHERE id=?
                """,
                (overall, session_id),
            )
            conn.execute(
                """
                INSERT INTO growth_snapshot (session_id, role, overall_score, hard_score, soft_score)
                VALUES (?, ?, ?, ?, ?)
                """,
                (session_id, role, overall, hard, soft),
            )

    def finish_session(self, session_id: str, overall_score: float | None = None) -> None:
        with self._connect() as conn:
            if overall_score is None:
                conn.execute(
                    """
                    UPDATE interview_session
                    SET ended_at=COALESCE(ended_at, CURRENT_TIMESTAMP)
                    WHERE id=?
                    """,
                    (session_id,),
                )
            else:
                conn.execute(
                    """
                    UPDATE interview_session
                    SET ended_at=COALESCE(ended_at, CURRENT_TIMESTAMP), overall_score=?
                    WHERE id=?
                    """,
                    (overall_score, session_id),
                )

    def list_history(self, role: Optional[str] = None, limit: int = 12) -> List[Dict[str, Any]]:
        query = """
            SELECT s.id, s.role, s.input_mode, s.started_at, s.ended_at, s.overall_score,
                   r.hard_score, r.soft_score
            FROM interview_session s
            LEFT JOIN interview_report r ON r.session_id = s.id
        """
        params: List[Any] = []
        if role:
            query += " WHERE s.role = ?"
            params.append(role)
        query += " ORDER BY s.started_at DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]

    def get_history_detail(self, session_id: str) -> Dict[str, Any] | None:
        with self._connect() as conn:
            session_row = conn.execute(
                "SELECT * FROM interview_session WHERE id = ?",
                (session_id,),
            ).fetchone()
            if not session_row:
                return None
            turn_rows = conn.execute(
                """
                SELECT turn_index, speaker, text, source, created_at
                FROM interview_turn
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                (session_id,),
            ).fetchall()
            report_row = conn.execute(
                "SELECT raw_report_json FROM interview_report WHERE session_id = ?",
                (session_id,),
            ).fetchone()

        return {
            "session": dict(session_row),
            "turns": [dict(row) for row in turn_rows],
            "report": json.loads(report_row["raw_report_json"]) if report_row else None,
        }

    def delete_session(self, session_id: str) -> bool:
        with self._connect() as conn:
            exists = conn.execute(
                "SELECT 1 FROM interview_session WHERE id = ?",
                (session_id,),
            ).fetchone()
            if not exists:
                return False

            conn.execute("DELETE FROM interview_turn WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM interview_report WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM growth_snapshot WHERE session_id = ?", (session_id,))
            conn.execute("DELETE FROM interview_session WHERE id = ?", (session_id,))
        return True

    def delete_history(self, role: Optional[str] = None) -> int:
        with self._connect() as conn:
            if role:
                rows = conn.execute(
                    "SELECT id FROM interview_session WHERE role = ?",
                    (role,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT id FROM interview_session").fetchall()

            session_ids = [str(row["id"]) for row in rows]
            if not session_ids:
                return 0

            placeholders = ",".join("?" for _ in session_ids)
            conn.execute(
                f"DELETE FROM interview_turn WHERE session_id IN ({placeholders})",
                session_ids,
            )
            conn.execute(
                f"DELETE FROM interview_report WHERE session_id IN ({placeholders})",
                session_ids,
            )
            conn.execute(
                f"DELETE FROM growth_snapshot WHERE session_id IN ({placeholders})",
                session_ids,
            )
            conn.execute(
                f"DELETE FROM interview_session WHERE id IN ({placeholders})",
                session_ids,
            )
        return len(session_ids)

    def growth_curve(self, role: Optional[str] = None, limit: int = 12) -> List[Dict[str, Any]]:
        query = """
            SELECT session_id, role, overall_score, hard_score, soft_score, created_at
            FROM growth_snapshot
        """
        params: List[Any] = []
        if role:
            query += " WHERE role = ?"
            params.append(role)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        points = [dict(row) for row in reversed(rows)]
        if points:
            return points
        return self._fallback_growth_curve(role=role, limit=limit)

    def _fallback_growth_curve(self, role: Optional[str] = None, limit: int = 12) -> List[Dict[str, Any]]:
        query = """
            SELECT
                id AS session_id,
                role,
                overall_score,
                COALESCE(overall_score, 0) AS hard_score,
                COALESCE(overall_score, 0) AS soft_score,
                COALESCE(ended_at, started_at) AS created_at
            FROM interview_session
            WHERE overall_score IS NOT NULL
        """
        params: List[Any] = []
        if role:
            query += " AND role = ?"
            params.append(role)
        query += " ORDER BY COALESCE(ended_at, started_at) DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in reversed(rows)]

    def _latest_report_payload(self, role: Optional[str] = None) -> Dict[str, Any] | None:
        query = """
            SELECT r.raw_report_json
            FROM interview_report r
            JOIN interview_session s ON s.id = r.session_id
        """
        params: List[Any] = []
        if role:
            query += " WHERE s.role = ?"
            params.append(role)
        query += " ORDER BY COALESCE(s.ended_at, s.started_at) DESC LIMIT 1"

        with self._connect() as conn:
            row = conn.execute(query, params).fetchone()
        if not row or not row["raw_report_json"]:
            return None
        try:
            payload = json.loads(row["raw_report_json"])
            return payload if isinstance(payload, dict) else None
        except Exception:
            return None

    def _weakness_hotspots(self, role: Optional[str] = None, limit: int = 3) -> List[Dict[str, Any]]:
        query = """
            SELECT r.raw_report_json
            FROM interview_report r
            JOIN interview_session s ON s.id = r.session_id
        """
        params: List[Any] = []
        if role:
            query += " WHERE s.role = ?"
            params.append(role)

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        counter: Counter[str] = Counter()
        for row in rows:
            raw_payload = row["raw_report_json"]
            if not raw_payload:
                continue
            try:
                payload = json.loads(raw_payload)
            except Exception:
                continue
            weaknesses = payload.get("weaknesses", []) if isinstance(payload, dict) else []
            if not isinstance(weaknesses, list):
                continue
            for weakness in weaknesses:
                cleaned = str(weakness).strip()
                if cleaned:
                    counter[cleaned] += 1

        hotspots: List[Dict[str, Any]] = []
        for name, count in counter.most_common(limit):
            hotspots.append({"name": name, "count": count})
        return hotspots

    def dashboard_summary(self, role: Optional[str] = None, recent_limit: int = 6, growth_limit: int = 8) -> Dict[str, Any]:
        aggregate_query = """
            SELECT
                COUNT(*) AS total_sessions,
                SUM(CASE WHEN ended_at IS NOT NULL THEN 1 ELSE 0 END) AS completed_sessions,
                AVG(overall_score) AS avg_score,
                MAX(overall_score) AS best_score
            FROM interview_session
        """
        params: List[Any] = []
        if role:
            aggregate_query += " WHERE role = ?"
            params.append(role)

        with self._connect() as conn:
            row = conn.execute(aggregate_query, params).fetchone()

        recent_sessions = self.list_history(role=role, limit=recent_limit)
        growth_points = self.growth_curve(role=role, limit=growth_limit)
        latest_report = self._latest_report_payload(role=role)
        weakness_hotspots = self._weakness_hotspots(role=role, limit=3)

        latest_score = None
        for session in recent_sessions:
            score = session.get("overall_score")
            if score is not None:
                latest_score = float(score)
                break

        return {
            "role": role,
            "total_sessions": int(row["total_sessions"]) if row and row["total_sessions"] is not None else 0,
            "completed_sessions": int(row["completed_sessions"]) if row and row["completed_sessions"] is not None else 0,
            "avg_score": round(float(row["avg_score"]), 2) if row and row["avg_score"] is not None else None,
            "best_score": round(float(row["best_score"]), 2) if row and row["best_score"] is not None else None,
            "latest_score": round(float(latest_score), 2) if latest_score is not None else None,
            "recent_sessions": recent_sessions,
            "growth_points": growth_points,
            "weakness_hotspots": weakness_hotspots,
            "latest_report": latest_report,
        }


class InterviewStorage:
    def __init__(self, db_path: str) -> None:
        driver = str(os.getenv("APP_DB_DRIVER", "sqlite")).strip().lower()
        self.driver = "mysql" if driver == "mysql" else "sqlite"
        if self.driver == "mysql":
            self._delegate = MySQLInterviewStorage(MySQLConfig.from_env())
            self.db_path = db_path
        else:
            self._delegate = SQLiteInterviewStorage(db_path)
            self.db_path = db_path

    def __getattr__(self, item: str) -> Any:
        return getattr(self._delegate, item)
