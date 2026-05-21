"""LLM provider abstraction.

`get_provider(name)` returns a cached LLMProvider for the given name
("gemini" | "azure" | "auto"). The "auto" provider composes
gemini-primary + azure-fallback with quota-triggered swap.
"""

from __future__ import annotations

from typing import Literal

from core.config import settings

from .azure_openai import AzureOpenAIProvider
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
from .fallback import AutoFallbackProvider
from .gemini import GeminiProvider

ProviderName = Literal["gemini", "azure", "auto"]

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
            fallback=_get_or_build("azure"),
        )
    return _get_or_build(resolved)


def _get_or_build(name: str) -> LLMProvider:
    if name in _PROVIDER_CACHE:
        return _PROVIDER_CACHE[name]
    if name == "gemini":
        provider: LLMProvider = GeminiProvider(api_key=settings.GEMINI_API_KEY)
    elif name == "azure":
        provider = AzureOpenAIProvider(
            api_key=settings.AZURE_OPENAI_KEY,
            endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            deployment=settings.AZURE_OPENAI_DEPLOYMENT,
        )
    else:
        raise ValueError(f"unknown provider: {name}")
    _PROVIDER_CACHE[name] = provider
    return provider


__all__ = [
    "AutoFallbackProvider",
    "AzureOpenAIProvider",
    "FunctionCallPart",
    "FunctionResponsePart",
    "GeminiProvider",
    "LLMProvider",
    "Message",
    "MessagePart",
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
