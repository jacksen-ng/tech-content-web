"""Thin Serper API wrapper.

Re-built in this repo from the sibling repo's web_search_service.py (no
import — sibling stays independent per CLAUDE.md §6). Simplified for v1:
only the Serper organic-search endpoint is consumed; the sibling's
parallel official-blog scrape is dropped because LibraryIndex already
covers the three publishers we care about.

Quota handling:
- A None / empty SERPER_API_KEY returns an empty list with a warning.
  The agent treats this as "search not available" and continues with
  the LibraryIndex-backed tools.
- HTTP 429 or messages containing "quota" / "rate" / "limit" raise
  SerperRateLimitError so the agent can surface a fixed message to the
  client (per plan §3.8).
"""

import logging
from dataclasses import dataclass

import httpx

from core.config import settings

log = logging.getLogger(__name__)

SERPER_API_URL = "https://google.serper.dev/search"
DEFAULT_NUM_RESULTS = 8
TIMEOUT_SECONDS = 10.0


@dataclass
class SerperHit:
    title: str
    snippet: str
    link: str
    published_at: str | None


class SerperRateLimitError(Exception):
    """Serper rejected the call due to quota/rate limiting."""


def search(query: str, num_results: int = DEFAULT_NUM_RESULTS) -> list[SerperHit]:
    api_key = settings.SERPER_API_KEY
    if not api_key:
        log.warning("SERPER_API_KEY not configured; skipping web search")
        return []

    try:
        response = httpx.post(
            SERPER_API_URL,
            json={"q": query, "num": num_results},
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            timeout=TIMEOUT_SECONDS,
        )
    except httpx.TimeoutException:
        log.error(f"serper timeout: {query[:80]}")
        return []
    except httpx.HTTPError as exc:
        log.error(f"serper request error: {exc}")
        return []

    if response.status_code == 429 or _is_quota_body(response.text):
        raise SerperRateLimitError(f"serper rate limited (status={response.status_code})")
    if response.status_code >= 400:
        log.error(f"serper http {response.status_code}: {response.text[:200]}")
        return []

    data = response.json()
    hits: list[SerperHit] = []
    for item in data.get("organic", [])[:num_results]:
        link = item.get("link") or ""
        if not link:
            continue
        hits.append(
            SerperHit(
                title=item.get("title", ""),
                snippet=item.get("snippet", ""),
                link=link,
                published_at=item.get("date"),
            )
        )
    log.info(f"serper '{query[:60]}' -> {len(hits)} hits")
    return hits


def _is_quota_body(body: str) -> bool:
    low = body.lower()
    return any(token in low for token in ("quota", "rate limit", "rate_limit", "too many"))
