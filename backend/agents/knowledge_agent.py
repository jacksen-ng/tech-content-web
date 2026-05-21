"""Fact-layer agent. Produces EvidencePack for fact-sensitive turns.

Pipeline:
1. Score LibraryIndex posts against the query via `library.search.score_by_title`.
2. For each top-N corpus hit, fetch the post detail and take the first
   `_CORPUS_SNIPPET_CHARS` of body_md as the FactItem snippet.
3. Call Serper for up to `max_serper` web results; trap
   `SerperRateLimitError` and record the degrade in `EvidencePack.notes`.
4. Judge availability per FactItem via a hybrid path: a JA+EN keyword
   pre-filter first, then a one-shot Gemini JSON call as fallback for
   posts that are inside the 30-day window. Older posts with no
   keyword match default to `("unknown", 0.6)` without invoking the
   LLM (policy: §3 demo cost discipline + 30-day "latest" window).
5. `has_recent_evidence` flips true when any FactItem.published_at is
   within 30 days of JST now. Drives the hedging language in the chat
   prompt's evidence block.

Availability is the §12.4 carve-out: it is LLM-judged when the keyword
map is silent, so callers must always render `availability_confidence`
and `source_url` alongside it. The agent never emits a bare assertion.
"""

import json
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Iterable

from agents.contracts import Availability, EvidencePack, FactItem
from agents.providers import LLMProvider, Message, TextPart
from library.index import LibraryIndex, PostRecord
from library.publishers import all_publishers, is_valid_publisher
from library.search import score_by_title
from search.serper import SerperHit, SerperRateLimitError, search as serper_search

log = logging.getLogger(__name__)

JST = timezone(timedelta(hours=9))
_RECENT_DAYS = 30
_CORPUS_SNIPPET_CHARS = 600
_MAX_LIBRARY_SCAN = 200

_AVAILABILITY_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "availability": {
            "type": "string",
            "enum": ["public", "preview", "restricted", "unknown"],
        },
        "confidence": {"type": "number"},
    },
    "required": ["availability", "confidence"],
}


_PREVIEW_MARKERS = (
    "preview",
    "beta",
    "early access",
    "limited preview",
    "waitlist",
    "プレビュー",
    "ベータ",
    "限定公開",
    "先行公開",
)
_RESTRICTED_MARKERS = (
    "enterprise only",
    "enterprise-only",
    "private preview",
    "invite-only",
    "invite only",
    "request access",
    "招待制",
    "エンタープライズ限定",
    "限定提供",
)
_PUBLIC_MARKERS = (
    "general availability",
    "generally available",
    "now available",
    " ga ",
    "open source",
    "open-source",
    "正式リリース",
    "一般提供",
    "公開しました",
)


_JUDGE_SYSTEM_PROMPT = (
    "You classify the availability state of an AI product or feature mentioned in a news / docs snippet.\n"
    "Output JSON only with keys `availability` and `confidence`.\n"
    "`availability` must be one of: public, preview, restricted, unknown.\n"
    "  - public: generally available, GA, open source, or otherwise unrestricted to typical users.\n"
    "  - preview: beta / preview / waitlist / limited release.\n"
    "  - restricted: invite-only / enterprise-only / private.\n"
    "  - unknown: cannot tell from the snippet.\n"
    "`confidence` is a float between 0.0 and 1.0.\n"
    "Return strictly: {\"availability\": \"...\", \"confidence\": 0.0}"
)


class KnowledgeAgent:
    def __init__(self, provider: LLMProvider, library_index: LibraryIndex) -> None:
        self._provider = provider
        self._library = library_index

    def gather(
        self,
        query: str,
        publisher_hint: str | None = None,
        max_corpus: int = 5,
        max_serper: int = 5,
    ) -> EvidencePack:
        notes: list[str] = []
        facts: list[FactItem] = []

        facts.extend(self._corpus_hits(query, publisher_hint, max_corpus))

        if max_serper > 0:
            try:
                facts.extend(self._serper_hits(query, max_serper))
            except SerperRateLimitError:
                notes.append("serper unavailable; corpus only")
                log.warning("knowledge_agent serper quota hit")
            except Exception as exc:
                notes.append(f"serper error: {exc}")
                log.warning(f"knowledge_agent serper error: {exc}")

        has_recent = any(_within_recent_days(f.published_at) for f in facts)

        return EvidencePack(
            query=query,
            facts=facts,
            has_recent_evidence=has_recent,
            generated_at=datetime.now(JST).isoformat(),
            notes="; ".join(notes),
        )

    def _corpus_hits(
        self,
        query: str,
        publisher_hint: str | None,
        limit: int,
    ) -> list[FactItem]:
        if publisher_hint and not is_valid_publisher(publisher_hint):
            publisher_hint = None
        self._library.ensure_loaded()
        publishers_to_scan = [publisher_hint] if publisher_hint else list(all_publishers())

        candidates: list[tuple[int, PostRecord]] = []
        for pub in publishers_to_scan:
            posts, _ = self._library.posts_for_publisher(pub, limit=_MAX_LIBRARY_SCAN, offset=0)
            candidates.extend(score_by_title(query, posts))
        candidates.sort(key=lambda x: x[0], reverse=True)

        out: list[FactItem] = []
        for _score, rec in candidates[:limit]:
            detail = self._library.post_detail(rec.source, rec.slug)
            snippet = ""
            if detail and detail.body_md:
                snippet = detail.body_md[:_CORPUS_SNIPPET_CHARS]
            availability, confidence = self._judge_availability(
                title=rec.title,
                snippet=snippet,
                published_at=_iso_or_none(rec.published_at),
            )
            out.append(FactItem(
                claim=rec.title or rec.url,
                source_url=rec.url,
                source_title=rec.title or rec.url,
                publisher=rec.publisher,
                availability=availability,
                availability_confidence=confidence,
                published_at=_iso_or_none(rec.published_at),
                retrieved_via="corpus",
                snippet=snippet,
            ))
        return out

    def _serper_hits(self, query: str, limit: int) -> list[FactItem]:
        hits: list[SerperHit] = serper_search(query, num_results=limit)
        out: list[FactItem] = []
        for h in hits:
            availability, confidence = self._judge_availability(
                title=h.title,
                snippet=h.snippet,
                published_at=h.published_at,
            )
            out.append(FactItem(
                claim=h.title,
                source_url=h.link,
                source_title=h.title,
                publisher=_publisher_key_from_url(h.link),
                availability=availability,
                availability_confidence=confidence,
                published_at=h.published_at,
                retrieved_via="serper",
                snippet=h.snippet,
            ))
        return out

    def _judge_availability(
        self,
        title: str,
        snippet: str,
        published_at: str | None,
    ) -> tuple[Availability, float]:
        keyword_label, keyword_confidence = _keyword_availability(title, snippet)
        if keyword_label != "unknown":
            return keyword_label, keyword_confidence

        if not _within_recent_days(published_at):
            return "unknown", 0.6

        return self._llm_judge_availability(title, snippet)

    def _llm_judge_availability(self, title: str, snippet: str) -> tuple[Availability, float]:
        user_prompt = f"Title: {title}\n\nSnippet:\n{snippet[:1200]}"
        try:
            text = self._provider.generate_json(
                messages=[Message(role="user", parts=[TextPart(text=user_prompt)])],
                system=_JUDGE_SYSTEM_PROMPT,
                schema=_AVAILABILITY_SCHEMA,
                temperature=0.0,
            ).strip()
            data = json.loads(text)
            label = data.get("availability", "unknown")
            if label not in ("public", "preview", "restricted", "unknown"):
                label = "unknown"
            confidence = float(data.get("confidence", 0.5))
            confidence = max(0.0, min(1.0, confidence))
            return label, confidence
        except Exception as exc:
            log.warning(f"availability llm fallback failed: {exc}")
            return "unknown", 0.5


def _keyword_availability(title: str, snippet: str) -> tuple[Availability, float]:
    haystack = f" {(title or '').lower()} {(snippet or '').lower()} "
    if any(m in haystack for m in _RESTRICTED_MARKERS):
        return "restricted", 0.85
    if any(m in haystack for m in _PREVIEW_MARKERS):
        return "preview", 0.85
    if any(m in haystack for m in _PUBLIC_MARKERS):
        return "public", 0.8
    return "unknown", 0.0


def _within_recent_days(published_at: str | None, days: int = _RECENT_DAYS) -> bool:
    parsed = _parse_published_at(published_at)
    if parsed is None:
        return False
    delta = datetime.now(timezone.utc) - parsed.astimezone(timezone.utc)
    return delta <= timedelta(days=days)


_SERPER_DATE_FORMATS = (
    "%b %d, %Y",
    "%B %d, %Y",
    "%Y-%m-%d",
    "%Y/%m/%d",
)


def _parse_published_at(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value.strip()
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed
    except ValueError:
        pass
    for fmt in _SERPER_DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def _iso_or_none(value) -> str | None:
    if value is None:
        return None
    try:
        return value.isoformat()
    except AttributeError:
        return str(value) if value else None


_HOSTNAME_PUBLISHER: dict[str, str] = {
    "anthropic.com": "anthropic",
    "claude.com": "anthropic",
    "code.claude.com": "anthropic",
    "openai.com": "openai",
    "developers.openai.com": "openai",
    "google.com": "google",
    "googleblog.com": "google",
    "developers.googleblog.com": "google",
    "opensource.googleblog.com": "google",
}


def _publisher_key_from_url(url: str) -> str:
    lowered = (url or "").lower()
    for host, key in _HOSTNAME_PUBLISHER.items():
        if host in lowered:
            return key
    return "web"
