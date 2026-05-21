"""Cross-provider error types and the fallback in-band sentinel.

ProviderSwitch is raised by AutoFallbackProvider.generate() so MainAgent
can emit a `provider_switch` SSE event before re-issuing against the
fallback. For streaming, the wrapper yields a chunk prefixed with
PROVIDER_SWITCH_PREFIX which MainAgent intercepts (it never reaches the
client as a `token`).
"""

from __future__ import annotations

PROVIDER_SWITCH_PREFIX = "__provider_switch__:"


class ProviderQuotaError(Exception):
    """Normalized quota / rate-limit error raised by a provider impl."""

    def __init__(self, provider: str, message: str = "") -> None:
        super().__init__(message or f"{provider} quota exceeded")
        self.provider = provider


class ProviderSwitch(Exception):
    """Signals that AutoFallbackProvider has decided to swap to a fallback.

    Caller (MainAgent tool loop) should emit a `provider_switch` event and
    then re-invoke the same method on the auto provider — the wrapper
    will route directly to the fallback on the retry.
    """

    def __init__(self, target_name: str) -> None:
        super().__init__(f"switching to {target_name}")
        self.target_name = target_name


def make_switch_chunk(target_name: str) -> str:
    return f"{PROVIDER_SWITCH_PREFIX}{target_name}"


def parse_switch_chunk(chunk: str) -> str | None:
    if chunk.startswith(PROVIDER_SWITCH_PREFIX):
        return chunk[len(PROVIDER_SWITCH_PREFIX):]
    return None
