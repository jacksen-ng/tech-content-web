"""Redis-backed conversation history keyed by session id.

Sessions live in Upstash Redis (REST client -- no connection pool to
manage from serverless instances), one JSON document per session under
`session:{id}` with a sliding 30-minute TTL. This replaces the v1
in-process dict, whose single-process assumption does not survive
Vercel instance recycling (spec 035 slice 3).

Mutation model: `Session.append` writes the whole document through to
Redis; callers that mutate scalar fields outside an append (the
`turn_count` increment at end-of-stream) call `SessionStore.save`
explicitly. If Redis is unreachable the store degrades to per-request
sessions -- fresh, unsaved -- the accepted demo-degradation mode in
this spec's fallback.md; every degradation is logged.

History is capped at MAX_TURNS most-recent messages per session.
Expiry is Redis-native (EXPIRE); there is no reaper.
"""

import json
import logging
import uuid
from dataclasses import dataclass, field

from upstash_redis import Redis

from core.config import settings

log = logging.getLogger(__name__)

TTL_SECONDS = 30 * 60
MAX_TURNS = 10
_KEY_PREFIX = "session:"


@dataclass
class Message:
    role: str
    content: str


@dataclass
class Session:
    session_id: str
    messages: list[Message] = field(default_factory=list)
    turn_count: int = 0
    conversation_mode: str = "chat"

    def append(self, role: str, content: str) -> None:
        self.messages.append(Message(role=role, content=content))
        if len(self.messages) > MAX_TURNS * 2:
            self.messages = self.messages[-(MAX_TURNS * 2):]
        store = getattr(self, "_store", None)
        if store is not None:
            store.save(self)


class SessionStore:
    def __init__(self) -> None:
        self._redis = Redis(
            url=settings.UPSTASH_REDIS_REST_URL,
            token=settings.UPSTASH_REDIS_REST_TOKEN,
        )

    def get_or_create(self, session_id: str | None) -> Session:
        if session_id:
            existing = self._load(session_id)
            if existing is not None:
                return existing
        new_id = session_id or uuid.uuid4().hex
        session = Session(session_id=new_id)
        session._store = self
        self.save(session)
        log.info(f"session created: {new_id}")
        return session

    def save(self, session: Session) -> None:
        payload = json.dumps(
            {
                "session_id": session.session_id,
                "messages": [{"role": m.role, "content": m.content} for m in session.messages],
                "turn_count": session.turn_count,
                "conversation_mode": session.conversation_mode,
            },
            ensure_ascii=False,
        )
        try:
            self._redis.set(_KEY_PREFIX + session.session_id, payload, ex=TTL_SECONDS)
        except Exception as exc:
            log.warning(f"session save failed for {session.session_id}: {exc}")

    def _load(self, session_id: str) -> Session | None:
        try:
            raw = self._redis.get(_KEY_PREFIX + session_id)
        except Exception as exc:
            log.warning(f"session load failed for {session_id}: {exc}")
            return None
        if raw is None:
            return None
        try:
            data = json.loads(raw)
        except ValueError:
            log.warning(f"session payload corrupt for {session_id}; recreating")
            return None
        session = Session(
            session_id=data["session_id"],
            messages=[Message(role=m["role"], content=m["content"]) for m in data.get("messages", [])],
            turn_count=data.get("turn_count", 0),
            conversation_mode=data.get("conversation_mode", "chat"),
        )
        session._store = self
        try:
            self._redis.expire(_KEY_PREFIX + session_id, TTL_SECONDS)
        except Exception as exc:
            log.warning(f"session ttl refresh failed for {session_id}: {exc}")
        return session


_singleton: SessionStore | None = None


def get_session_store() -> SessionStore:
    global _singleton
    if _singleton is None:
        _singleton = SessionStore()
    return _singleton
