"""LLM provider abstraction.

`get_provider(name)` returns a cached LLMProvider for the given name
("gemini" | "openai" | "claude" | "auto"). The "auto" provider composes
gemini-primary + openai-fallback with quota-triggered swap; "claude" is
a directly-selectable third provider and takes no part in auto-fallback.
"""

from __future__ import annotations

from typing import Literal

from core.config import settings

from .base import (
    FunctionCallPart,
    FunctionResponsePart,
    LLMProvider,
    Message,
    MessagePart,
    StepResult,
    TextPart,
    ToolDecl,
    ToolParam,
)
from .errors import (
    PROVIDER_SWITCH_PREFIX,
    ProviderQuotaError,
    ProviderSwitch,
    make_switch_chunk,
    parse_switch_chunk,
)
from .anthropic_provider import AnthropicProvider
from .fallback import AutoFallbackProvider
from .gemini import GeminiProvider
from .openai_provider import OpenAIProvider

ProviderName = Literal["gemini", "openai", "claude", "auto"]

_PROVIDER_CACHE: dict[str, LLMProvider] = {}


def get_provider(name: ProviderName | None = None) -> LLMProvider:
    """Return a cached provider for the given name.

    Falls back to `settings.LLM_PROVIDER_DEFAULT` when name is None. The
    "auto" provider is constructed fresh per request because its
    internal `_switched` flag is per-conversation state — caching it
    across requests would leak prior switches.
    """
    resolved = name or settings.LLM_PROVIDER_DEFAULT
    if resolved == "auto":
        return AutoFallbackProvider(
            primary=_get_or_build("gemini"),
            fallback=_get_or_build("openai"),
        )
    return _get_or_build(resolved)


def _get_or_build(name: str) -> LLMProvider:
    if name in _PROVIDER_CACHE:
        return _PROVIDER_CACHE[name]
    if name == "gemini":
        provider: LLMProvider = GeminiProvider(api_key=settings.GEMINI_API_KEY)
    elif name == "openai":
        provider = OpenAIProvider(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL,
        )
    elif name == "claude":
        provider = AnthropicProvider(
            api_key=settings.ANTHROPIC_API_KEY,
            model=settings.ANTHROPIC_MODEL,
        )
    else:
        raise ValueError(f"unknown provider: {name}")
    _PROVIDER_CACHE[name] = provider
    return provider


__all__ = [
    "AnthropicProvider",
    "AutoFallbackProvider",
    "FunctionCallPart",
    "FunctionResponsePart",
    "GeminiProvider",
    "LLMProvider",
    "Message",
    "MessagePart",
    "OpenAIProvider",
    "PROVIDER_SWITCH_PREFIX",
    "ProviderName",
    "ProviderQuotaError",
    "ProviderSwitch",
    "StepResult",
    "TextPart",
    "ToolDecl",
    "ToolParam",
    "get_provider",
    "make_switch_chunk",
    "parse_switch_chunk",
]
