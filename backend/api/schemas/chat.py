"""Pydantic schemas for the /chat/stream HTTP API.

Wire shape:
- Request: ChatRequest. Optional session_id; server issues one if absent
  and echoes it via the first SSE event.
- Response: SSE stream. Event JSON shapes are defined here for
  documentation and unit tests; on the wire they are emitted as
  `data: <json>\\n\\n` by the route module.
"""

from typing import Literal

from pydantic import BaseModel, Field

PublisherKey = Literal["anthropic", "openai", "google"]
ChatMode = Literal["chat", "draft", "explore", "optimize"]
UserLevel = Literal["beginner", "intermediate", "advanced"]
UserRole = Literal["student", "junior", "mid", "senior", "other"]
LlmProvider = Literal["gemini", "openai", "auto"]


class UserProfile(BaseModel):
    level: UserLevel = "intermediate"
    role: UserRole | None = None
    ai_coding_tools: list[str] = Field(default_factory=list)
    interest_topics: list[str] = Field(default_factory=list)


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str = Field(min_length=1, max_length=5000)
    publisher: PublisherKey | None = None
    topic: str | None = Field(default=None, max_length=200)
    mode: ChatMode = "chat"
    web_search: bool = True
    user_profile: UserProfile | None = None
    provider: LlmProvider | None = None


class SseSession(BaseModel):
    type: Literal["session"] = "session"
    session_id: str


class SseToken(BaseModel):
    type: Literal["token"] = "token"
    text: str


class SseToolCall(BaseModel):
    type: Literal["tool_call"] = "tool_call"
    name: str
    args: dict


class SseSource(BaseModel):
    type: Literal["source"] = "source"
    title: str
    url: str
    publisher: str
    availability: Literal["public", "preview", "restricted", "unknown"] | None = None
    published_at: str | None = None


class SsePropose(BaseModel):
    type: Literal["propose"] = "propose"
    topic: str
    outline: str | None = None
    target_audience: str | None = None
    angle: str | None = None


class SseError(BaseModel):
    type: Literal["error"] = "error"
    message: str


class SseProviderSwitch(BaseModel):
    type: Literal["provider_switch"] = "provider_switch"
    provider: Literal["gemini", "openai"]


class SseDone(BaseModel):
    type: Literal["done"] = "done"
