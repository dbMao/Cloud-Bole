from __future__ import annotations

import os
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Iterator

try:
    import pymysql
    from pymysql.cursors import DictCursor
except ImportError:  # pragma: no cover
    pymysql = None  # type: ignore[assignment]
    DictCursor = Any  # type: ignore[misc,assignment]


@dataclass(frozen=True)
class MySQLConfig:
    host: str
    port: int
    user: str
    password: str
    database: str
    charset: str = "utf8mb4"
    connect_timeout: int = 10

    @classmethod
    def from_env(cls) -> "MySQLConfig":
        return cls(
            host=os.getenv("MYSQL_HOST", "").strip(),
            port=int(os.getenv("MYSQL_PORT", "3306").strip() or "3306"),
            user=os.getenv("MYSQL_USER", "").strip(),
            password=os.getenv("MYSQL_PASSWORD", "").strip(),
            database=os.getenv("MYSQL_DATABASE", "").strip(),
            charset=os.getenv("MYSQL_CHARSET", "utf8mb4").strip() or "utf8mb4",
            connect_timeout=max(1, int(os.getenv("MYSQL_CONNECT_TIMEOUT", "10").strip() or "10")),
        )

    def validate(self) -> None:
        missing: list[str] = []
        if not self.host:
            missing.append("MYSQL_HOST")
        if not self.user:
            missing.append("MYSQL_USER")
        if not self.password:
            missing.append("MYSQL_PASSWORD")
        if not self.database:
            missing.append("MYSQL_DATABASE")
        if missing:
            joined = ", ".join(missing)
            raise ValueError(f"MySQL config is incomplete. Please set: {joined}")


@contextmanager
def mysql_connection(config: MySQLConfig | None = None) -> Iterator["pymysql.connections.Connection"]:
    if pymysql is None:
        raise RuntimeError("Missing dependency `pymysql`. Run `pip install -r backend/requirements.txt` first.")

    cfg = config or MySQLConfig.from_env()
    cfg.validate()

    conn = pymysql.connect(
        host=cfg.host,
        port=cfg.port,
        user=cfg.user,
        password=cfg.password,
        database=cfg.database,
        charset=cfg.charset,
        connect_timeout=cfg.connect_timeout,
        cursorclass=DictCursor,
        autocommit=False,
    )
    try:
        yield conn
    finally:
        conn.close()


def test_mysql_connection(config: MySQLConfig | None = None) -> bool:
    with mysql_connection(config) as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 AS ok")
            row = cursor.fetchone()
    return bool(row and row.get("ok") == 1)
