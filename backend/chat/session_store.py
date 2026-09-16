"""Owner-checked Redis conversations with a sliding thirty-minute lifetime.

Spec 042 isolates records under chat:v2 and refuses storage uncertainty.
Both append and final saves condition writes on the original owner. Old
ownerless records are never read or claimed. Concurrent writes by the
same owner retain the existing whole-document last-writer behavior.
"""

import json
import logging
import re
import uuid
from dataclasses import dataclass, field

from upstash_redis import Redis
from fastapi import HTTPException

from core.config import settings

log = logging.getLogger(__name__)

TTL_SECONDS = 30 * 60
MAX_TURNS = 10
_KEY_PREFIX = "chat:v2:"

_READ_SCRIPT = """
local raw = redis.call('GET', KEYS[1])
if not raw then return {0} end
local ok, data = pcall(cjson.decode, raw)
if not ok or type(data) ~= 'table' then return {-2} end
if type(data.owner_user_id) ~= 'string' or data.owner_user_id == '' then return {-2} end
if data.owner_user_id ~= ARGV[1] then return {-1} end
redis.call('EXPIRE', KEYS[1], ARGV[2])
return {1, raw}
"""

_SAVE_SCRIPT = """
local raw = redis.call('GET', KEYS[1])
if not raw then return -1 end
local ok, data = pcall(cjson.decode, raw)
if not ok or type(data) ~= 'table' then return -2 end
if type(data.owner_user_id) ~= 'string' or data.owner_user_id == '' then return -2 end
if data.owner_user_id ~= ARGV[1] then return -1 end
redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])
return 1
"""


def _unavailable() -> HTTPException:
    return HTTPException(status_code=503, detail="会話を確認できません。編集中の内容を保存して、再度お試しください。")


def _not_found() -> HTTPException:
    return HTTPException(status_code=404, detail="この会話は利用できません。新しい会話を開始してください。")


@dataclass
class Message:
    role: str
    content: str


@dataclass
class Session:
    session_id: str
    owner_user_id: str = ""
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

    def get_or_create(self, session_id: str | None, owner_user_id: str) -> Session:
        if not owner_user_id:
            raise _not_found()
        if session_id:
            if not re.fullmatch(r"[a-f0-9]{32}", session_id):
                raise _not_found()
            existing = self._load(session_id, owner_user_id)
            if existing is not None:
                return existing
        for _ in range(3):
            session = Session(session_id=uuid.uuid4().hex, owner_user_id=owner_user_id)
            try:
                created = self._redis.set(
                    _KEY_PREFIX + session.session_id,
                    self._payload(session),
                    ex=TTL_SECONDS,
                    nx=True,
                )
            except Exception as exc:
                log.warning("conversation creation unavailable")
                raise _unavailable() from exc
            if created:
                session._store = self
                return session
        raise _unavailable()

    @staticmethod
    def _payload(session: Session) -> str:
        return json.dumps(
            {
                "session_id": session.session_id,
                "owner_user_id": session.owner_user_id,
                "messages": [{"role": m.role, "content": m.content} for m in session.messages],
                "turn_count": session.turn_count,
                "conversation_mode": session.conversation_mode,
            },
            ensure_ascii=False,
        )

    def save(self, session: Session) -> None:
        if not session.owner_user_id or not re.fullmatch(r"[a-f0-9]{32}", session.session_id):
            raise _not_found()
        try:
            result = self._redis.eval(
                _SAVE_SCRIPT,
                keys=[_KEY_PREFIX + session.session_id],
                args=[session.owner_user_id, self._payload(session), str(TTL_SECONDS)],
            )
        except Exception as exc:
            log.warning("conversation save unavailable")
            raise _unavailable() from exc
        if result == -1:
            raise _not_found()
        if result != 1:
            raise _unavailable()

    def _load(self, session_id: str, owner_user_id: str) -> Session | None:
        try:
            result = self._redis.eval(
                _READ_SCRIPT,
                keys=[_KEY_PREFIX + session_id],
                args=[owner_user_id, str(TTL_SECONDS)],
            )
        except Exception as exc:
            log.warning("conversation lookup unavailable")
            raise _unavailable() from exc
        if result == [0]:
            return None
        if result == [-1]:
            raise _not_found()
        if not isinstance(result, list) or len(result) != 2 or result[0] != 1:
            raise _unavailable()
        try:
            data = json.loads(result[1])
            if data["session_id"] != session_id or data["owner_user_id"] != owner_user_id:
                raise ValueError("Invalid session identity")
            messages = data["messages"]
            if not isinstance(messages, list) or len(messages) > MAX_TURNS * 2:
                raise ValueError("Invalid message list")
            if any(not isinstance(m, dict) or m.get("role") not in {"user", "assistant", "system", "tool"} or not isinstance(m.get("content"), str) for m in messages):
                raise ValueError("Invalid message")
            turns = data["turn_count"]
            mode = data["conversation_mode"]
            if type(turns) is not int or turns < 0 or not isinstance(mode, str):
                raise ValueError("Invalid session state")
        except (ValueError, TypeError, KeyError) as exc:
            log.warning("conversation payload invalid")
            raise _unavailable() from exc
        session = Session(
            session_id=data["session_id"],
            owner_user_id=owner_user_id,
            messages=[Message(role=m["role"], content=m["content"]) for m in messages],
            turn_count=turns,
            conversation_mode=mode,
        )
        session._store = self
        return session


_singleton: SessionStore | None = None


def get_session_store() -> SessionStore:
    global _singleton
    if _singleton is None:
        _singleton = SessionStore()
    return _singleton
