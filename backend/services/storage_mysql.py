from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from datetime import datetime
import json
from typing import Any, Dict, Iterator, List, Optional

from backend.mysql_client import MySQLConfig, pymysql

try:
    from pymysql.cursors import DictCursor
except Exception:  # pragma: no cover
    DictCursor = Any  # type: ignore[assignment,misc]


MYSQL_SCHEMA_STATEMENTS: List[str] = [
    """
    CREATE TABLE IF NOT EXISTS interview_session (
        id CHAR(32) PRIMARY KEY,
        role VARCHAR(64) NOT NULL,
        input_mode VARCHAR(32) NOT NULL,
        started_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        ended_at DATETIME NULL,
        overall_score DOUBLE NULL,
        KEY idx_session_role_started (role, started_at),
        KEY idx_session_started (started_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS interview_turn (
        id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        session_id CHAR(32) NOT NULL,
        turn_index INT NOT NULL,
        speaker VARCHAR(32) NOT NULL,
        text LONGTEXT NOT NULL,
        source VARCHAR(64) NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        KEY idx_turn_session (session_id),
        KEY idx_turn_session_turn (session_id, turn_index),
        CONSTRAINT fk_turn_session
            FOREIGN KEY (session_id) REFERENCES interview_session(id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS interview_report (
        session_id CHAR(32) PRIMARY KEY,
        hard_score DOUBLE NOT NULL,
        soft_score DOUBLE NOT NULL,
        overall_score DOUBLE NOT NULL,
        strengths_json LONGTEXT NOT NULL,
        weaknesses_json LONGTEXT NOT NULL,
        suggestions_json LONGTEXT NOT NULL,
        practice_plan_json LONGTEXT NOT NULL,
        raw_report_json LONGTEXT NOT NULL,
        updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        CONSTRAINT fk_report_session
            FOREIGN KEY (session_id) REFERENCES interview_session(id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS growth_snapshot (
        id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        session_id CHAR(32) NOT NULL,
        role VARCHAR(64) NOT NULL,
        overall_score DOUBLE NOT NULL,
        hard_score DOUBLE NOT NULL,
        soft_score DOUBLE NOT NULL,
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        KEY idx_growth_role_created (role, created_at),
        KEY idx_growth_session (session_id),
        CONSTRAINT fk_growth_session
            FOREIGN KEY (session_id) REFERENCES interview_session(id)
            ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
]


def _row_to_dict(row: Dict[str, Any]) -> Dict[str, Any]:
    payload = dict(row)
    for key, value in payload.items():
        if isinstance(value, datetime):
            payload[key] = value.strftime("%Y-%m-%d %H:%M:%S")
    return payload


class MySQLInterviewStorage:
    def __init__(self, config: MySQLConfig) -> None:
        self.config = config

    @contextmanager
    def _connect(self, with_database: bool = True) -> Iterator["pymysql.connections.Connection"]:
        if pymysql is None:
            raise RuntimeError("Missing dependency `pymysql`. Run `pip install -r backend/requirements.txt` first.")

        kwargs: Dict[str, Any] = {
            "host": self.config.host,
            "port": self.config.port,
            "user": self.config.user,
            "password": self.config.password,
            "charset": self.config.charset,
            "connect_timeout": self.config.connect_timeout,
            "cursorclass": DictCursor,
            "autocommit": False,
        }
        if with_database:
            kwargs["database"] = self.config.database

        conn = pymysql.connect(**kwargs)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self) -> None:
        database_name = self.config.database.replace("`", "")
        with self._connect(with_database=False) as conn:
            with conn.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        with self._connect() as conn:
            with conn.cursor() as cursor:
                for statement in MYSQL_SCHEMA_STATEMENTS:
                    cursor.execute(statement)

    def create_session(self, role: str, input_mode: str) -> str:
        import uuid

        session_id = uuid.uuid4().hex
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO interview_session (id, role, input_mode) VALUES (%s, %s, %s)",
                    (session_id, role, input_mode),
                )
        return session_id

    def count_sessions(self, role: Optional[str] = None) -> int:
        query = "SELECT COUNT(*) AS total FROM interview_session"
        params: List[Any] = []
        if role:
            query += " WHERE role = %s"
            params.append(role)
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                row = cursor.fetchone()
        return int(row["total"]) if row and row["total"] is not None else 0

    def add_turn(self, session_id: str, turn_index: int, speaker: str, text: str, source: str = "") -> None:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO interview_turn (session_id, turn_index, speaker, text, source) VALUES (%s, %s, %s, %s, %s)",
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
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO interview_report (
                        session_id, hard_score, soft_score, overall_score,
                        strengths_json, weaknesses_json, suggestions_json, practice_plan_json, raw_report_json
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        hard_score=VALUES(hard_score),
                        soft_score=VALUES(soft_score),
                        overall_score=VALUES(overall_score),
                        strengths_json=VALUES(strengths_json),
                        weaknesses_json=VALUES(weaknesses_json),
                        suggestions_json=VALUES(suggestions_json),
                        practice_plan_json=VALUES(practice_plan_json),
                        raw_report_json=VALUES(raw_report_json)
                    """,
                    (session_id, hard, soft, overall, strengths, weaknesses, suggestions, practice_plan, raw),
                )
                cursor.execute(
                    "UPDATE interview_session SET ended_at=COALESCE(ended_at, CURRENT_TIMESTAMP), overall_score=%s WHERE id=%s",
                    (overall, session_id),
                )
                cursor.execute(
                    "INSERT INTO growth_snapshot (session_id, role, overall_score, hard_score, soft_score) VALUES (%s, %s, %s, %s, %s)",
                    (session_id, role, overall, hard, soft),
                )

    def finish_session(self, session_id: str, overall_score: float | None = None) -> None:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                if overall_score is None:
                    cursor.execute(
                        "UPDATE interview_session SET ended_at=COALESCE(ended_at, CURRENT_TIMESTAMP) WHERE id=%s",
                        (session_id,),
                    )
                else:
                    cursor.execute(
                        "UPDATE interview_session SET ended_at=COALESCE(ended_at, CURRENT_TIMESTAMP), overall_score=%s WHERE id=%s",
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
            query += " WHERE s.role = %s"
            params.append(role)
        query += " ORDER BY s.started_at DESC LIMIT %s"
        params.append(limit)

        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                rows = cursor.fetchall()
        return [_row_to_dict(row) for row in rows]

    def get_history_detail(self, session_id: str) -> Dict[str, Any] | None:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM interview_session WHERE id = %s", (session_id,))
                session_row = cursor.fetchone()
                if not session_row:
                    return None
                cursor.execute(
                    "SELECT turn_index, speaker, text, source, created_at FROM interview_turn WHERE session_id = %s ORDER BY id ASC",
                    (session_id,),
                )
                turn_rows = cursor.fetchall()
                cursor.execute("SELECT raw_report_json FROM interview_report WHERE session_id = %s", (session_id,))
                report_row = cursor.fetchone()

        return {
            "session": _row_to_dict(session_row),
            "turns": [_row_to_dict(row) for row in turn_rows],
            "report": json.loads(report_row["raw_report_json"]) if report_row else None,
        }

    def delete_session(self, session_id: str) -> bool:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 AS ok FROM interview_session WHERE id = %s", (session_id,))
                if not cursor.fetchone():
                    return False
                cursor.execute("DELETE FROM interview_turn WHERE session_id = %s", (session_id,))
                cursor.execute("DELETE FROM interview_report WHERE session_id = %s", (session_id,))
                cursor.execute("DELETE FROM growth_snapshot WHERE session_id = %s", (session_id,))
                cursor.execute("DELETE FROM interview_session WHERE id = %s", (session_id,))
        return True

    def delete_history(self, role: Optional[str] = None) -> int:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                if role:
                    cursor.execute("SELECT id FROM interview_session WHERE role = %s", (role,))
                else:
                    cursor.execute("SELECT id FROM interview_session")
                session_ids = [str(row["id"]) for row in cursor.fetchall()]
                if not session_ids:
                    return 0
                placeholders = ",".join("%s" for _ in session_ids)
                cursor.execute(f"DELETE FROM interview_turn WHERE session_id IN ({placeholders})", session_ids)
                cursor.execute(f"DELETE FROM interview_report WHERE session_id IN ({placeholders})", session_ids)
                cursor.execute(f"DELETE FROM growth_snapshot WHERE session_id IN ({placeholders})", session_ids)
                cursor.execute(f"DELETE FROM interview_session WHERE id IN ({placeholders})", session_ids)
        return len(session_ids)

    def growth_curve(self, role: Optional[str] = None, limit: int = 12) -> List[Dict[str, Any]]:
        query = "SELECT session_id, role, overall_score, hard_score, soft_score, created_at FROM growth_snapshot"
        params: List[Any] = []
        if role:
            query += " WHERE role = %s"
            params.append(role)
        query += " ORDER BY created_at DESC LIMIT %s"
        params.append(limit)

        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                rows = cursor.fetchall()
        points = [_row_to_dict(row) for row in reversed(rows)]
        if points:
            return points
        return self._fallback_growth_curve(role=role, limit=limit)

    def _fallback_growth_curve(self, role: Optional[str] = None, limit: int = 12) -> List[Dict[str, Any]]:
        query = """
            SELECT id AS session_id, role, overall_score,
                   COALESCE(overall_score, 0) AS hard_score,
                   COALESCE(overall_score, 0) AS soft_score,
                   COALESCE(ended_at, started_at) AS created_at
            FROM interview_session
            WHERE overall_score IS NOT NULL
        """
        params: List[Any] = []
        if role:
            query += " AND role = %s"
            params.append(role)
        query += " ORDER BY COALESCE(ended_at, started_at) DESC LIMIT %s"
        params.append(limit)

        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                rows = cursor.fetchall()
        return [_row_to_dict(row) for row in reversed(rows)]

    def _latest_report_payload(self, role: Optional[str] = None) -> Dict[str, Any] | None:
        query = "SELECT r.raw_report_json FROM interview_report r JOIN interview_session s ON s.id = r.session_id"
        params: List[Any] = []
        if role:
            query += " WHERE s.role = %s"
            params.append(role)
        query += " ORDER BY COALESCE(s.ended_at, s.started_at) DESC LIMIT 1"

        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                row = cursor.fetchone()
        if not row or not row["raw_report_json"]:
            return None
        try:
            payload = json.loads(row["raw_report_json"])
            return payload if isinstance(payload, dict) else None
        except Exception:
            return None

    def _weakness_hotspots(self, role: Optional[str] = None, limit: int = 3) -> List[Dict[str, Any]]:
        query = "SELECT r.raw_report_json FROM interview_report r JOIN interview_session s ON s.id = r.session_id"
        params: List[Any] = []
        if role:
            query += " WHERE s.role = %s"
            params.append(role)
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                rows = cursor.fetchall()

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
        return [{"name": name, "count": count} for name, count in counter.most_common(limit)]

    def dashboard_summary(self, role: Optional[str] = None, recent_limit: int = 6, growth_limit: int = 8) -> Dict[str, Any]:
        query = """
            SELECT COUNT(*) AS total_sessions,
                   SUM(CASE WHEN ended_at IS NOT NULL THEN 1 ELSE 0 END) AS completed_sessions,
                   AVG(overall_score) AS avg_score,
                   MAX(overall_score) AS best_score
            FROM interview_session
        """
        params: List[Any] = []
        if role:
            query += " WHERE role = %s"
            params.append(role)
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                row = cursor.fetchone()

        recent_sessions = self.list_history(role=role, limit=recent_limit)
        growth_points = self.growth_curve(role=role, limit=growth_limit)
        latest_report = self._latest_report_payload(role=role)
        weakness_hotspots = self._weakness_hotspots(role=role, limit=3)
        latest_score = next((float(s["overall_score"]) for s in recent_sessions if s.get("overall_score") is not None), None)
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
