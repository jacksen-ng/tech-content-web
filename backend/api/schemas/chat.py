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
LlmProvider = Literal["gemini", "openai", "claude", "auto"]
WorkflowKind = Literal["generate_new", "improve_existing"]
WorkflowStage = Literal[
    "intake",
    "brief",
    "brief_suggest",
    "outline",
    "support",
    "propose_draft",
    "draft",
    "ingest",
    "analyze",
    "advice",
    "rewrite",
    "compare",
]
PhaseAgent = Literal["main", "knowledge", "content"]
PhaseState = Literal["active", "done"]


class UserProfile(BaseModel):
    level: UserLevel = "intermediate"
    role: UserRole | None = None
    ai_coding_tools: list[str] = Field(default_factory=list)
    interest_topics: list[str] = Field(default_factory=list)


class ArticleBrief(BaseModel):
    topic: str | None = Field(default=None, max_length=500)
    key_message: str | None = Field(default=None, max_length=300)
    content_type: str | None = Field(default=None, max_length=100)
    target_readers: str | None = Field(default=None, max_length=200)
    purpose: str | None = Field(default=None, max_length=300)
    reader_outcome: str | None = Field(default=None, max_length=300)
    tools_used: list[str] = Field(default_factory=list, max_length=12)
    problem: str | None = Field(default=None, max_length=1000)
    solution: str | None = Field(default=None, max_length=1000)
    code_strategy: str | None = Field(default=None, max_length=200)
    visual_plan: str | None = Field(default=None, max_length=200)
    outline: str | None = Field(default=None, max_length=3000)
    prerequisites: str | None = Field(default=None, max_length=1000)
    environment: str | None = Field(default=None, max_length=1000)
    verification_method: str | None = Field(default=None, max_length=1000)
    actual_result: str | None = Field(default=None, max_length=1000)
    limitations: str | None = Field(default=None, max_length=1000)


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str = Field(min_length=1, max_length=5000)
    publisher: PublisherKey | None = None
    topic: str | None = Field(default=None, max_length=200)
    mode: ChatMode = "chat"
    web_search: bool = True
    user_profile: UserProfile | None = None
    provider: LlmProvider | None = None
    workflow: WorkflowKind | None = None
    stage: WorkflowStage | None = None
    existing_content: str | None = Field(default=None, max_length=50000)
    article_brief: ArticleBrief | None = None
    revision_feedback: str | None = Field(default=None, max_length=2000)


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
    workflow: WorkflowKind | None = None
    stage: WorkflowStage | None = None
    article_brief: ArticleBrief | None = None


class BriefSuggestions(BaseModel):
    topics: list[str] = Field(default_factory=list)
    purposes: list[str] = Field(default_factory=list)
    problems: list[str] = Field(default_factory=list)
    solutions: list[str] = Field(default_factory=list)
    target_readers: list[str] = Field(default_factory=list)
    tools_used: list[str] = Field(default_factory=list)
    key_messages: list[str] = Field(default_factory=list)
    article_brief: ArticleBrief | None = None


class SseBriefSuggestions(BaseModel):
    type: Literal["brief_suggestions"] = "brief_suggestions"
    suggestions: BriefSuggestions


class SseError(BaseModel):
    type: Literal["error"] = "error"
    message: str


class SseProviderSwitch(BaseModel):
    type: Literal["provider_switch"] = "provider_switch"
    provider: Literal["gemini", "openai"]


class PhaseMeta(BaseModel):
    sources: int | None = None
    chars: int | None = None


class SsePhase(BaseModel):
    type: Literal["phase"] = "phase"
    agent: PhaseAgent
    state: PhaseState
    meta: PhaseMeta | None = None


class SseDone(BaseModel):
    type: Literal["done"] = "done"
