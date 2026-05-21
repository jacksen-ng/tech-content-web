"""AutoFallbackProvider — primary first, swap to fallback on quota.

`generate()` and `generate_json()` raise ProviderSwitch the first time
primary 429s, then route directly to the fallback on the retry. The
caller (MainAgent) uses that exception to emit a `provider_switch` SSE
event before re-invoking.

`stream()` cannot raise mid-iteration cleanly, so it yields an in-band
sentinel chunk (PROVIDER_SWITCH_PREFIX) which MainAgent intercepts.
"""

from __future__ import annotations

import logging
from typing import Any, Iterator

from .base import LLMProvider, Message, StepResult, ToolDecl
from .errors import ProviderSwitch, make_switch_chunk

log = logging.getLogger(__name__)


class AutoFallbackProvider(LLMProvider):
    name = "auto"

    def __init__(self, primary: LLMProvider, fallback: LLMProvider) -> None:
        self._primary = primary
        self._fallback = fallback
        self._switched = False

    @property
    def active(self) -> LLMProvider:
        return self._fallback if self._switched else self._primary

    def generate(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> StepResult:
        if self._switched:
            return self._fallback.generate(messages, system, tools, temperature, max_tokens)
        try:
            return self._primary.generate(messages, system, tools, temperature, max_tokens)
        except Exception as exc:
            if self._primary.is_quota_error(exc):
                log.warning(f"primary={self._primary.name} quota; switching to {self._fallback.name}")
                self._switched = True
                raise ProviderSwitch(self._fallback.name) from exc
            raise

    def stream(
        self,
        messages: list[Message],
        system: str,
        tools: list[ToolDecl] | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> Iterator[str]:
        if self._switched:
            yield from self._fallback.stream(messages, system, tools, temperature, max_tokens)
            return

        try:
            for chunk in self._primary.stream(messages, system, tools, temperature, max_tokens):
                yield chunk
            return
        except Exception as exc:
            if not self._primary.is_quota_error(exc):
                raise
            log.warning(f"primary={self._primary.name} quota mid-stream; switching to {self._fallback.name}")
            self._switched = True

        yield make_switch_chunk(self._fallback.name)
        yield from self._fallback.stream(messages, system, tools, temperature, max_tokens)

    def generate_json(
        self,
        messages: list[Message],
        system: str,
        schema: dict[str, Any] | None = None,
        temperature: float = 0.0,
    ) -> str:
        if self._switched:
            return self._fallback.generate_json(messages, system, schema, temperature)
        try:
            return self._primary.generate_json(messages, system, schema, temperature)
        except Exception as exc:
            if self._primary.is_quota_error(exc):
                log.warning(f"primary={self._primary.name} quota in json mode; switching to {self._fallback.name}")
                self._switched = True
                return self._fallback.generate_json(messages, system, schema, temperature)
            raise

    def is_quota_error(self, exc: BaseException) -> bool:
        return self.active.is_quota_error(exc)
