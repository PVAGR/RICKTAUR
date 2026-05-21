import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

import httpx


@dataclass
class MemoryEvent:
    id: int
    user_id: str
    session_id: str
    kind: str
    content: str
    created_at: str


class MemoryStore(Protocol):
    def add_event(self, user_id: str, session_id: str, kind: str, content: str) -> int:
        ...

    def recent(self, user_id: str, limit: int = 8) -> list[MemoryEvent]:
        ...

    def search(self, user_id: str, query: str, limit: int = 8) -> list[MemoryEvent]:
        ...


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


class MemoryGatewayStore:
    """HTTP memory adapter for Mem0/Zep-compatible gateway services."""

    def __init__(self, base_url: str, api_key: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def add_event(self, user_id: str, session_id: str, kind: str, content: str) -> int:
        payload = {
            "user_id": user_id,
            "session_id": session_id,
            "kind": kind,
            "content": content,
        }
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(
                f"{self.base_url}/events",
                headers=self._headers(),
                json=payload,
            )
        if resp.status_code >= 400:
            raise RuntimeError(f"Memory gateway add_event failed ({resp.status_code})")
        body = resp.json() if resp.content else {}
        return int(body.get("event_id", 0))

    def recent(self, user_id: str, limit: int = 8) -> list[MemoryEvent]:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(
                f"{self.base_url}/recent",
                headers=self._headers(),
                params={"user_id": user_id, "limit": limit},
            )
        if resp.status_code >= 400:
            return []
        rows = resp.json().get("items", [])
        return [
            MemoryEvent(
                id=int(item.get("id", 0)),
                user_id=user_id,
                session_id=str(item.get("session_id", "gateway")),
                kind=str(item.get("kind", "event")),
                content=str(item.get("content", "")),
                created_at=str(item.get("created_at", "")),
            )
            for item in rows
        ]

    def search(self, user_id: str, query: str, limit: int = 8) -> list[MemoryEvent]:
        payload = {
            "user_id": user_id,
            "query": query,
            "limit": limit,
        }
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(
                f"{self.base_url}/search",
                headers=self._headers(),
                json=payload,
            )
        if resp.status_code >= 400:
            return []
        rows = resp.json().get("items", [])
        return [
            MemoryEvent(
                id=int(item.get("id", 0)),
                user_id=user_id,
                session_id=str(item.get("session_id", "gateway")),
                kind=str(item.get("kind", "event")),
                content=str(item.get("content", "")),
                created_at=str(item.get("created_at", "")),
            )
            for item in rows
        ]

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
