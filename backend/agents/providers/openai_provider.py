"""OpenAIProvider — wraps openai.OpenAI.

Translates neutral Message lists into OpenAI Chat Completions messages.
Function-call id synthesis: when Gemini-originated FunctionCallParts
(id=None) cross over to OpenAI (e.g. via the auto-fallback path), we
synthesize stable IDs so the matching tool-response can reference them
via `tool_call_id`. This pairing is required by OpenAI but ignored by
Gemini.

Streaming runs without `tools` (final tool-free text pass); the
non-streaming path is the one that returns tool_calls.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Iterator, TYPE_CHECKING

if TYPE_CHECKING:
    from openai import OpenAI as _OpenAIClient

from .base import (
    FunctionCallPart,
    FunctionResponsePart,
    LLMProvider,
    Message,
    StepResult,
    TextPart,
    ToolDecl,
)
from .schema import to_openai

log = logging.getLogger(__name__)

DEFAULT_MODEL = "gpt-6-luna"


class OpenAIProvider(LLMProvider):
    name = "openai"

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
    ) -> None:
        if not api_key:
            raise ValueError("OpenAIProvider requires a non-empty api_key")
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError(
                "openai package is not installed. Rebuild the backend image "
                "after adding `openai>=1.40` to requirements.txt."
            ) from exc
        self._client: _OpenAIClient = OpenAI(api_key=api_key)
        self._model = model

    def generate(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> StepResult:
        oai_messages = _to_openai_messages(system, messages)
        kwargs: dict[str, Any] = {
            "model": self._model,
            "messages": oai_messages,
            "stream": False,
        }
        if _supports_custom_temperature(self._model):
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_completion_tokens"] = max_tokens
        if tools:
            kwargs["tools"] = [to_openai(t) for t in tools]
            kwargs["tool_choice"] = "auto"
            if _is_reasoning_chat_model(self._model):
                kwargs["reasoning_effort"] = "none"
        response = self._client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        message = choice.message
        text = message.content or ""
        calls: list[FunctionCallPart] = []
        for tc in message.tool_calls or []:
            if tc.type != "function":
                continue
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                log.warning(f"openai returned non-json tool args: {tc.function.arguments!r}")
                args = {}
            calls.append(
                FunctionCallPart(name=tc.function.name, args=args, id=tc.id)
            )
        finish = choice.finish_reason or "stop"
        finish_reason = "tool_calls" if calls else ("length" if finish == "length" else "stop")
        return StepResult(text=text, function_calls=calls, finish_reason=finish_reason)  # type: ignore[arg-type]

    def stream(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Iterator[str]:
        oai_messages = _to_openai_messages(system, messages)
        kwargs: dict[str, Any] = {
            "model": self._model,
            "messages": oai_messages,
            "stream": True,
        }
        if _supports_custom_temperature(self._model):
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_completion_tokens"] = max_tokens
        for chunk in self._client.chat.completions.create(**kwargs):
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            content = getattr(delta, "content", None)
            if content:
                yield content

    def generate_json(
        self,
        messages: list[Message],
        system: str,
        schema: dict[str, Any] | None = None,
        temperature: float = 0.0,
    ) -> str:
        oai_messages = _to_openai_messages(system, messages)
        if schema is not None:
            response_format: dict[str, Any] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "structured_output",
                    "schema": _ensure_strict_schema(schema),
                    "strict": True,
                },
            }
        else:
            response_format = {"type": "json_object"}
        kwargs: dict[str, Any] = {
            "model": self._model,
            "messages": oai_messages,
            "stream": False,
            "response_format": response_format,
        }
        if _supports_custom_temperature(self._model):
            kwargs["temperature"] = temperature
        response = self._client.chat.completions.create(**kwargs)
        return response.choices[0].message.content or ""

    def is_quota_error(self, exc: BaseException) -> bool:
        if type(exc).__name__ in ("RateLimitError", "APIStatusError"):
            return True
        status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
        if status in (429, 503):
            return True
        text = str(exc).lower()
        return any(token in text for token in (
            "rate limit", "rate_limit", "quota", "429",
            "unavailable", "503",
        ))


def _to_openai_messages(system: str, messages: list[Message]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if system:
        out.append({"role": "system", "content": system})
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
            entry: dict[str, Any] = {"role": "assistant"}
            text_combined = "".join(text_pieces)
            if text_combined:
                entry["content"] = text_combined
            if function_calls:
                tool_calls: list[dict[str, Any]] = []
                for fc in function_calls:
                    call_id = fc.id or _synthesize_id(call_index, fc.name)
                    pending_call_ids[(msg_idx, fc.name)] = call_id
                    call_index += 1
                    tool_calls.append({
                        "id": call_id,
                        "type": "function",
                        "function": {
                            "name": fc.name,
                            "arguments": json.dumps(fc.args, ensure_ascii=False),
                        },
                    })
                entry["tool_calls"] = tool_calls
            out.append(entry)
            continue

        if function_responses:
            for fr in function_responses:
                call_id = fr.id or _lookup_pending(pending_call_ids, fr.name)
                content = _serialize_function_response(fr.response)
                out.append({
                    "role": "tool",
                    "tool_call_id": call_id,
                    "content": content,
                })
            continue

        role = "user" if msg.role in ("user", "tool") else msg.role
        text_combined = "".join(text_pieces)
        if text_combined:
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


_REASONING_CHAT_PREFIXES = ("gpt-5.6", "gpt-6")


def _is_reasoning_chat_model(model: str) -> bool:
    """Return whether the model needs the GPT-5.6+ Chat Completions parameter set."""
    return model.startswith(_REASONING_CHAT_PREFIXES)


def _supports_custom_temperature(model: str) -> bool:
    """Return whether Chat Completions accepts non-default temperature."""
    return not _is_reasoning_chat_model(model)
