"""Mapping from scraper source slugs to publisher rollup keys.

Single source of truth for "the 3 companies" the UI surfaces. New
scraper sources must register here before they show up in the library
API. Kept consistent with the analyzer report's publisher rollup so
both surfaces speak about the same groupings.
"""

_SOURCE_TO_PUBLISHER: dict[str, str] = {
    "anthropic": "anthropic",
    "claude-docs": "anthropic",
    "openai-codex": "openai",
    "openai-blog": "openai",
    "google-developers": "google",
    "google-opensource": "google",
}

_DISPLAY_NAMES: dict[str, str] = {
    "anthropic": "Anthropic",
    "openai": "OpenAI",
    "google": "Google",
}

PUBLISHER_KEYS: tuple[str, ...] = ("anthropic", "openai", "google")


def publisher_for(source: str) -> str | None:
    return _SOURCE_TO_PUBLISHER.get(source)


def all_publishers() -> tuple[str, ...]:
    return PUBLISHER_KEYS


def display_name_for(publisher: str) -> str:
    return _DISPLAY_NAMES.get(publisher, publisher)


def is_valid_publisher(publisher: str) -> bool:
    return publisher in _DISPLAY_NAMES
