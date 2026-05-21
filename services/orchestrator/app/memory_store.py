import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class MemoryEvent:
    id: int
    user_id: str
    session_id: str
    kind: str
    content: str
    created_at: str


class SQLiteMemoryStore:
    def __init__(self, sqlite_path: str) -> None:
        self.sqlite_path = sqlite_path
        sqlite_parent = Path(sqlite_path).parent
        sqlite_parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.sqlite_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        conn = self._connect()
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS memory_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def add_event(self, user_id: str, session_id: str, kind: str, content: str) -> int:
        now = datetime.now(timezone.utc).isoformat()
        conn = self._connect()
        try:
            cur = conn.execute(
                """
                INSERT INTO memory_events (user_id, session_id, kind, content, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (user_id, session_id, kind, content, now),
            )
            conn.commit()
            return int(cur.lastrowid)
        finally:
            conn.close()

    def recent(self, user_id: str, limit: int = 8) -> list[MemoryEvent]:
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT id, user_id, session_id, kind, content, created_at
                FROM memory_events
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()
            return [MemoryEvent(**dict(row)) for row in rows]
        finally:
            conn.close()

    def search(self, user_id: str, query: str, limit: int = 8) -> list[MemoryEvent]:
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT id, user_id, session_id, kind, content, created_at
                FROM memory_events
                WHERE user_id = ?
                  AND content LIKE ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, f"%{query}%", limit),
            ).fetchall()
            return [MemoryEvent(**dict(row)) for row in rows]
        finally:
            conn.close()
