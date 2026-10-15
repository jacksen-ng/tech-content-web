"""AnthropicProvider — wraps anthropic.Anthropic (Claude Sonnet 5.5).

Translates neutral Message lists into Anthropic Messages API shapes.
Three Claude-specific constraints shape this implementation:

- Claude Sonnet 5.5 rejects non-default sampling parameters with HTTP 400,
  so the `temperature` argument accepted by the LLMProvider interface is
  deliberately never forwarded to the API.
- `max_tokens` is a required parameter on the Messages API (optional on
  OpenAI), so DEFAULT_MAX_TOKENS applies whenever the caller passes None.
- The `thinking` parameter is omitted entirely: Sonnet 5.5 runs adaptive
  thinking by default, and an explicit config would need re-tuning per
  model generation.

Function-call id synthesis mirrors openai_provider.py: history that
originated on a provider whose FunctionCallParts carry id=None gets
stable synthesized ids so tool_result blocks can reference them via
`tool_use_id`, which the Messages API requires.

Streaming runs without `tools` (final tool-free text pass); the
non-streaming path is the one that returns tool_use blocks. A
`stop_reason == "refusal"` response maps to finish_reason "error" with
a fixed Japanese notice instead of surfacing empty content.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Iterator, TYPE_CHECKING

if TYPE_CHECKING:
    from anthropic import Anthropic as _AnthropicClient

from .base import (
    FunctionCallPart,
    FunctionResponsePart,
    LLMProvider,
    Message,
    StepResult,
    TextPart,
    ToolDecl,
)
from .schema import to_anthropic

log = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-sonnet-5-5"
DEFAULT_MAX_TOKENS = 16000

_REFUSAL_TEXT = "リクエストは安全性の観点から処理できませんでした。表現を変えてもう一度お試しください。"


class AnthropicProvider(LLMProvider):
    name = "claude"

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
    ) -> None:
        if not api_key:
            raise ValueError("AnthropicProvider requires a non-empty api_key")
        try:
            from anthropic import Anthropic
        except ImportError as exc:
            raise RuntimeError(
                "anthropic package is not installed. Rebuild the backend image "
                "after adding `anthropic>=0.117` to requirements.txt."
            ) from exc
        self._client: _AnthropicClient = Anthropic(api_key=api_key)
        self._model = model

    def generate(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> StepResult:
        kwargs = self._base_kwargs(system, messages, max_tokens)
        if tools:
            kwargs["tools"] = [to_anthropic(t) for t in tools]
        response = self._client.messages.create(**kwargs)

        text_pieces: list[str] = []
        calls: list[FunctionCallPart] = []
        for block in response.content:
            if block.type == "text":
                text_pieces.append(block.text)
            elif block.type == "tool_use":
                args = block.input if isinstance(block.input, dict) else {}
                calls.append(FunctionCallPart(name=block.name, args=args, id=block.id))
        text = "".join(text_pieces)

        stop = response.stop_reason or "end_turn"
        if stop == "refusal":
            log.warning("anthropic returned stop_reason=refusal")
            return StepResult(
                text=text or _REFUSAL_TEXT,
                function_calls=[],
                finish_reason="error",
            )
        if calls or stop == "tool_use":
            finish_reason = "tool_calls"
        elif stop == "max_tokens":
            finish_reason = "length"
        else:
            finish_reason = "stop"
        return StepResult(text=text, function_calls=calls, finish_reason=finish_reason)  # type: ignore[arg-type]

    def stream(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Iterator[str]:
        kwargs = self._base_kwargs(system, messages, max_tokens)
        with self._client.messages.stream(**kwargs) as stream:
            for text in stream.text_stream:
                if text:
                    yield text

    def generate_json(
        self,
        messages: list[Message],
        system: str,
        schema: dict[str, Any] | None = None,
        temperature: float = 0.0,
    ) -> str:
        kwargs = self._base_kwargs(system, messages, None)
        if schema is not None:
            kwargs["output_config"] = {
                "format": {
                    "type": "json_schema",
                    "schema": _ensure_strict_schema(schema),
                }
            }
        else:
            plain = kwargs.get("system") or ""
            kwargs["system"] = (
                f"{plain}\n\nRespond with a single valid JSON object and nothing else."
            ).strip()
        response = self._client.messages.create(**kwargs)
        if response.stop_reason == "refusal":
            log.warning("anthropic returned stop_reason=refusal in generate_json")
            return json.dumps({"error": _REFUSAL_TEXT}, ensure_ascii=False)
        return "".join(
            block.text for block in response.content if block.type == "text"
        )

    def is_quota_error(self, exc: BaseException) -> bool:
        if type(exc).__name__ in ("RateLimitError", "APIStatusError"):
            return True
        status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
        if status in (429, 503, 529):
            return True
        text = str(exc).lower()
        return any(token in text for token in (
            "rate limit", "rate_limit", "quota", "429",
            "overloaded", "529", "unavailable", "503",
        ))

    def _base_kwargs(
        self,
        system: str,
        messages: list[Message],
        max_tokens: int | None,
    ) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "model": self._model,
            "max_tokens": max_tokens or DEFAULT_MAX_TOKENS,
            "messages": _to_anthropic_messages(messages),
        }
        if system:
            kwargs["system"] = system
        return kwargs


def _to_anthropic_messages(messages: list[Message]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    call_index = 0
    pending_call_ids: dict[tuple[int, str], str] = {}
    for msg_idx, msg in enumerate(messages):
        text_pieces: list[str] = []
        function_calls: list[FunctionCallPart] = []
        function_responses: list[FunctionResponsePart] = []
        for part in msg.parts:
            if isinstance(part, TextPart):
                text_pieces.append(part.text)
            elif isinstance(part, FunctionCallPart):
                function_calls.append(part)
            elif isinstance(part, FunctionResponsePart):
                function_responses.append(part)

        if msg.role == "assistant" or function_calls:
            content: list[dict[str, Any]] = []
            text_combined = "".join(text_pieces)
            if text_combined:
                content.append({"type": "text", "text": text_combined})
            for fc in function_calls:
                call_id = fc.id or _synthesize_id(call_index, fc.name)
                pending_call_ids[(msg_idx, fc.name)] = call_id
                call_index += 1
                content.append({
                    "type": "tool_use",
                    "id": call_id,
                    "name": fc.name,
                    "input": fc.args,
                })
            if content:
                out.append({"role": "assistant", "content": content})
            continue

        if function_responses:
            blocks: list[dict[str, Any]] = []
            for fr in function_responses:
                call_id = fr.id or _lookup_pending(pending_call_ids, fr.name)
                blocks.append({
                    "type": "tool_result",
                    "tool_use_id": call_id,
                    "content": _serialize_function_response(fr.response),
                })
            out.append({"role": "user", "content": blocks})
            continue

        text_combined = "".join(text_pieces)
        if text_combined:
            role = "user" if msg.role in ("user", "tool") else msg.role
            out.append({"role": role, "content": text_combined})
    return out


def _synthesize_id(index: int, name: str) -> str:
    return f"call_{index}_{name}"


def _lookup_pending(pending: dict[tuple[int, str], str], name: str) -> str:
    for key, call_id in reversed(list(pending.items())):
        if key[1] == name:
            return call_id
    return _synthesize_id(0, name)


def _serialize_function_response(payload: dict[str, Any]) -> str:
    if "result" in payload and isinstance(payload["result"], str):
        return payload["result"]
    return json.dumps(payload, ensure_ascii=False)


def _ensure_strict_schema(schema: dict[str, Any]) -> dict[str, Any]:
    out = dict(schema)
    if out.get("type") == "object":
        out.setdefault("additionalProperties", False)
    return out
