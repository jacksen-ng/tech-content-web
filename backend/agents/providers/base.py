"""Provider-neutral types and the LLMProvider ABC.

The agents above this layer (MainAgent, ContentAgent, KnowledgeAgent,
Narrator) talk only in terms of `Message`, `ToolDecl`, and `StepResult`
— provider impls translate to/from each SDK's native shapes internally.

Why text-only streaming: today's MainAgent runs the tool loop in
non-streaming mode and only streams the final tool-free response.
That side-steps OpenAI's per-token tool-call argument deltas (Gemini
doesn't return function_call parts in stream mode at all). If a future
feature needs streamed tool-calls we add `stream_with_tools()` then.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Iterator, Literal

Role = Literal["system", "user", "assistant", "tool"]
FinishReason = Literal["stop", "tool_calls", "length", "error"]
ParamType = Literal["string", "integer", "number", "boolean", "object", "array"]


@dataclass(frozen=True)
class TextPart:
    text: str


@dataclass(frozen=True)
class FunctionCallPart:
    name: str
    args: dict[str, Any]
    id: str | None = None


@dataclass(frozen=True)
class FunctionResponsePart:
    name: str
    response: dict[str, Any]
    id: str | None = None


MessagePart = TextPart | FunctionCallPart | FunctionResponsePart


@dataclass
class Message:
    role: Role
    parts: list[MessagePart]


@dataclass(frozen=True)
class ToolParam:
    name: str
    type: ParamType
    description: str | None = None
    nullable: bool = False
    enum: list[str] | None = None
    items: "ToolParam | None" = None


@dataclass(frozen=True)
class ToolDecl:
    name: str
    description: str
    params: list[ToolParam] = field(default_factory=list)
    required: list[str] = field(default_factory=list)


@dataclass
class StepResult:
    text: str
    function_calls: list[FunctionCallPart]
    finish_reason: FinishReason


class LLMProvider(ABC):
    name: str

    @abstractmethod
    def generate(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> StepResult: ...

    @abstractmethod
    def stream(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Iterator[str]: ...

    @abstractmethod
    def generate_json(
        self,
        messages: list[Message],
        system: str,
        schema: dict[str, Any] | None = None,
        temperature: float = 0.0,
    ) -> str: ...

    @abstractmethod
    def is_quota_error(self, exc: BaseException) -> bool: ...
