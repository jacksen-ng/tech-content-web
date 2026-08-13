"""POST /chat/stream — SSE streaming chat endpoint.

Wraps MainAgent.stream(...) (a sync generator of (type, payload) tuples)
and serialises each tuple as a `data: <json>\\n\\n` line. The handler
itself is async so FastAPI does not block the event loop; the generator
runs in the request thread because the LLM SDKs do their own I/O
internally.

Provider selection happens here: the request's `provider` field (or
`settings.LLM_PROVIDER_DEFAULT`) decides which LLMProvider gets passed
into `agent.stream(...)`.

This is the only metered route: it spends the operator's LLM API keys, so
it is the one endpoint behind Supabase authentication and the daily
request caps. Both run before the agent does any work -- `require_user`
rejects an unverified caller with 401, and `check_and_increment` refuses
a request that would exceed a cap with 429 (or 503 if the counter store
is unreachable, which fails closed by design; spec 038).
"""

import json
import logging

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from agents.main_agent import MainAgent
from agents.providers import get_provider
from api.auth import AuthenticatedUser, require_user
from api.deps import (
    main_agent_dep,
    session_store_dep,
)
from api.schemas.chat import ChatRequest
from chat.session_store import SessionStore
from core import rate_limit
from core.config import settings

log = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])


@router.post("/chat/stream")
async def chat_stream(
    req: ChatRequest,
    agent: MainAgent = Depends(main_agent_dep),
    sessions: SessionStore = Depends(session_store_dep),
    user: AuthenticatedUser = Depends(require_user),
):
    rate_limit.check_and_increment(user.user_id)
    session = sessions.get_or_create(req.session_id)
    user_profile = req.user_profile.model_dump() if req.user_profile else None
    provider_name = req.provider or settings.LLM_PROVIDER_DEFAULT
    provider = get_provider(provider_name)

    def event_stream():
        try:
            for kind, payload in agent.stream(
                session=session,
                provider=provider,
                message=req.message,
                publisher=req.publisher,
                topic=req.topic,
                mode=req.mode,
                web_search=req.web_search,
                user_profile=user_profile,
                workflow=req.workflow,
                stage=req.stage,
                existing_content=req.existing_content,
                article_brief=req.article_brief.model_dump() if req.article_brief else None,
                revision_feedback=req.revision_feedback,
            ):
                yield _format_event(kind, payload)
        except Exception as exc:
            log.exception(f"chat stream crashed: {exc}")
            yield _format_event("error", "内部エラーが発生しました。")
            yield _format_event("done", None)
        finally:
            session.turn_count += 1
            sessions.save(session)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


def _format_event(kind: str, payload: object) -> str:
    if kind == "session":
        body = {"type": "session", "session_id": payload}
    elif kind == "token":
        body = {"type": "token", "text": payload}
    elif kind == "tool_call":
        body = {"type": "tool_call", **(payload if isinstance(payload, dict) else {})}
    elif kind == "source" and isinstance(payload, dict):
        body = {"type": "source", **payload}
    elif kind == "propose" and isinstance(payload, dict):
        body = {"type": "propose", **payload}
    elif kind == "phase" and isinstance(payload, dict):
        body = {"type": "phase", **payload}
    elif kind == "brief_suggestions" and isinstance(payload, dict):
        body = {"type": "brief_suggestions", "suggestions": payload}
    elif kind == "provider_switch":
        body = {"type": "provider_switch", "provider": str(payload)}
    elif kind == "error":
        body = {"type": "error", "message": str(payload)}
    elif kind == "done":
        body = {"type": "done"}
    else:
        body = {"type": kind}
    return f"data: {json.dumps(body, ensure_ascii=False)}\n\n"
