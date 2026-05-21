"""In-memory conversation history keyed by session id.

Single-process scope only — consistent with the v1 Cloud Run posture in
CLAUDE.md §9. Future login work (per plan §7.6) will layer a
`user_id -> list[session_id]` index on top of this store without
changing the wire protocol.

History is capped at MAX_TURNS most-recent messages per session. Stale
sessions are reaped lazily on the next access — there is no background
sweeper.
"""

import logging
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

log = logging.getLogger(__name__)

TTL = timedelta(minutes=30)
MAX_TURNS = 10


@dataclass
class Message:
    role: str
    content: str


@dataclass
class Session:
    session_id: str
    messages: list[Message] = field(default_factory=list)
    last_seen: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    turn_count: int = 0
    conversation_mode: str = "chat"

    def append(self, role: str, content: str) -> None:
        self.messages.append(Message(role=role, content=content))
        if len(self.messages) > MAX_TURNS * 2:
            self.messages = self.messages[-(MAX_TURNS * 2):]
        self.last_seen = datetime.now(timezone.utc)


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()

    def get_or_create(self, session_id: str | None) -> Session:
        with self._lock:
            self._reap_expired()
            if session_id and session_id in self._sessions:
                session = self._sessions[session_id]
                session.last_seen = datetime.now(timezone.utc)
                return session
            new_id = session_id or _new_session_id()
            session = Session(session_id=new_id)
            self._sessions[new_id] = session
            log.info(f"session created: {new_id}")
            return session

    def _reap_expired(self) -> None:
        now = datetime.now(timezone.utc)
        stale = [sid for sid, s in self._sessions.items() if now - s.last_seen > TTL]
        for sid in stale:
            del self._sessions[sid]
        if stale:
            log.info(f"reaped {len(stale)} expired sessions")


def _new_session_id() -> str:
    return uuid.uuid4().hex


_singleton: SessionStore | None = None


def get_session_store() -> SessionStore:
    global _singleton
    if _singleton is None:
        _singleton = SessionStore()
    return _singleton
