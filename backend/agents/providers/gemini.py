"""GeminiProvider — wraps google.genai.Client.

Translates neutral Message lists into google.genai.types.Content + Part
trees, calls generate_content / generate_content_stream, and converts
results back into StepResult / token chunks. Quota detection matches
the prior `_is_gemini_quota` logic from main_agent.py.
"""

from __future__ import annotations

import logging
from typing import Any, Iterator

from google import genai
from google.genai import types as gtypes

from .base import (
    FunctionCallPart,
    FunctionResponsePart,
    LLMProvider,
    Message,
    StepResult,
    TextPart,
    ToolDecl,
)
from .schema import to_gemini

log = logging.getLogger(__name__)

DEFAULT_MODEL = "gemini-2.5-flash"


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL) -> None:
        if not api_key:
            raise ValueError("GeminiProvider requires a non-empty api_key")
        self._client = genai.Client(api_key=api_key)
        self._model = model

    @property
    def client(self) -> genai.Client:
        return self._client

    def generate(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> StepResult:
        config = self._build_config(system, tools, temperature, max_tokens)
        contents = _to_gemini_contents(messages)
        response = self._client.models.generate_content(
            model=self._model,
            contents=contents,
            config=config,
        )
        return _response_to_step(response)

    def stream(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Iterator[str]:
        config = self._build_config(system, tools, temperature, max_tokens)
        contents = _to_gemini_contents(messages)
        for chunk in self._client.models.generate_content_stream(
            model=self._model,
            contents=contents,
            config=config,
        ):
            text = chunk.text or ""
            if text:
                yield text

    def generate_json(
        self,
        messages: list[Message],
        system: str,
        schema: dict[str, Any] | None = None,
        temperature: float = 0.0,
    ) -> str:
        config = gtypes.GenerateContentConfig(
            system_instruction=system,
            temperature=temperature,
            response_mime_type="application/json",
        )
        contents = _to_gemini_contents(messages)
        response = self._client.models.generate_content(
            model=self._model,
            contents=contents,
            config=config,
        )
        parts = _response_parts(response)
        return "".join(p.text for p in parts if getattr(p, "text", None))

    def is_quota_error(self, exc: BaseException) -> bool:
        text = str(exc).lower()
        if any(token in text for token in (
            "quota",
            "rate limit",
            "rate_limit",
            "resource_exhausted",
            "resource exhausted",
            "429",
            "unavailable",
            "503",
            "high demand",
        )):
            return True
        status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
        return status in (429, 503)

    def _build_config(
        self,
        system: str,
        tools: list[ToolDecl] | None,
        temperature: float,
        max_tokens: int | None,
    ) -> gtypes.GenerateContentConfig:
        kwargs: dict[str, Any] = {
            "system_instruction": system,
            "temperature": temperature,
        }
        if max_tokens is not None:
            kwargs["max_output_tokens"] = max_tokens
        if tools:
            kwargs["tools"] = [
                gtypes.Tool(function_declarations=[to_gemini(t) for t in tools])
            ]
        return gtypes.GenerateContentConfig(**kwargs)


def _to_gemini_contents(messages: list[Message]) -> list[gtypes.Content]:
    contents: list[gtypes.Content] = []
    for msg in messages:
        role = _gemini_role(msg.role)
        parts: list[gtypes.Part] = []
        for part in msg.parts:
            if isinstance(part, TextPart):
                parts.append(gtypes.Part(text=part.text))
            elif isinstance(part, FunctionCallPart):
                parts.append(
                    gtypes.Part(
                        function_call=gtypes.FunctionCall(
                            name=part.name,
                            args=part.args,
                        )
                    )
                )
            elif isinstance(part, FunctionResponsePart):
                parts.append(
                    gtypes.Part.from_function_response(
                        name=part.name,
                        response=part.response,
                    )
                )
        if parts:
            contents.append(gtypes.Content(role=role, parts=parts))
    return contents


def _gemini_role(role: str) -> str:
    if role == "assistant":
        return "model"
    if role == "tool":
        return "user"
    return role


def _response_to_step(response: Any) -> StepResult:
    parts = _response_parts(response)
    text_pieces: list[str] = []
    calls: list[FunctionCallPart] = []
    for part in parts:
        if getattr(part, "text", None):
            text_pieces.append(part.text)
        fc = getattr(part, "function_call", None)
        if fc and fc.name:
            calls.append(
                FunctionCallPart(name=fc.name, args=dict(fc.args or {}))
            )
    finish_reason: str = "tool_calls" if calls else "stop"
    return StepResult(
        text="".join(text_pieces),
        function_calls=calls,
        finish_reason=finish_reason,  # type: ignore[arg-type]
    )


def _response_parts(response: Any) -> list[gtypes.Part]:
    parts: list[gtypes.Part] = []
    for candidate in getattr(response, "candidates", None) or []:
        content = getattr(candidate, "content", None)
        if content and getattr(content, "parts", None):
            parts.extend(content.parts)
    return parts
