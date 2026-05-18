"""RawPost dataclass, Source protocol, and shared RSS source class.

A source's `fetch_posts()` is responsible for returning RawPost objects
with `body_md` already populated. For RSS-backed sources this means a
second per-item HTTP fetch (RSS feeds typically only carry summaries);
for HTML-scraped sources, body extraction happens in the same pass.

The RSSSource base class implements the RSS pattern so individual
publisher modules (openai.py, deepmind.py) reduce to a 3-line subclass.

`wrap_with_source_header` prepends a blockquote pointing back at the
original URL so a reader of body_md can always trace it to its source
without needing to also open the JSON envelope.
"""

import logging
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from time import mktime
from typing import Protocol

import feedparser
import httpx
from markdownify import markdownify

from core.config import settings

log = logging.getLogger(__name__)


@dataclass
class RawPost:
    source: str
    url: str
    title: str
    body_md: str
    published_at: datetime | None
    scraped_at: datetime
    slug: str | None = None


class Source(Protocol):
    name: str

    def fetch_posts(self) -> list[RawPost]: ...


class RSSSource:
    """Base class for RSS-backed sources. Subclass and set name + feed_url."""

    name: str = ""
    feed_url: str = ""

    def fetch_posts(self) -> list[RawPost]:
        if not self.feed_url:
            raise ValueError(f"{self.name}: feed_url not configured")
        try:
            response = httpx.get(
                self.feed_url,
                timeout=30,
                follow_redirects=True,
                headers={"User-Agent": settings.USER_AGENT},
            )
            response.raise_for_status()
            feed = feedparser.parse(response.text)
        except Exception as exc:
            log.warning(f"{self.name}: feed fetch failed: {exc}")
            return []

        cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.SCRAPE_CUTOFF_HOURS)
        out: list[RawPost] = []
        for entry in feed.entries:
            if len(out) >= settings.MAX_ARTICLES_PER_SOURCE:
                break
            published = _parse_feed_date(entry)
            if published and published < cutoff:
                continue
            url = entry.get("link", "").strip()
            title = entry.get("title", "").strip()
            if not url or not title:
                continue
            try:
                body_md = fetch_body_as_markdown(url)
            except RateLimitedError:
                log.error(f"{self.name}: rate-limited or forbidden on {url}; stopping this source")
                break
            except Exception as exc:
                log.warning(f"{self.name}: body fetch failed for {url}: {exc}")
                continue
            body_md = wrap_with_source_header(body_md, url, published)
            out.append(
                RawPost(
                    source=self.name,
                    url=url,
                    title=title,
                    body_md=body_md,
                    published_at=published,
                    scraped_at=datetime.now(timezone.utc),
                )
            )
        return out


class RateLimitedError(Exception):
    """Raised when the server responds with 429 or 403; caller should stop."""


def fetch_body_as_markdown(url: str) -> str:
    """GET a URL and convert response HTML to markdown. Politeness sleep included."""

    response = httpx.get(
        url,
        timeout=30,
        follow_redirects=True,
        headers={"User-Agent": settings.USER_AGENT},
    )
    if response.status_code in (429, 403):
        raise RateLimitedError(f"status {response.status_code} on {url}")
    response.raise_for_status()
    md = markdownify(response.text, heading_style="ATX").strip()
    if settings.REQUEST_DELAY_SECONDS > 0:
        time.sleep(settings.REQUEST_DELAY_SECONDS)
    return md


def fetch_raw_text(url: str) -> str:
    """GET a URL and return the raw response text (no HTML→md conversion).

    Used for endpoints that already return markdown (e.g. Claude Code's .md doc URLs).
    """

    response = httpx.get(
        url,
        timeout=30,
        follow_redirects=True,
        headers={"User-Agent": settings.USER_AGENT},
    )
    if response.status_code in (429, 403):
        raise RateLimitedError(f"status {response.status_code} on {url}")
    response.raise_for_status()
    text = response.text.strip()
    if settings.REQUEST_DELAY_SECONDS > 0:
        time.sleep(settings.REQUEST_DELAY_SECONDS)
    return text


def wrap_with_source_header(body_md: str, url: str, published_at: datetime | None = None) -> str:
    """Prepend a blockquote header with source URL and (if known) publish date."""

    header_lines = [f"> **Source:** [{url}]({url})"]
    if published_at is not None:
        header_lines.append(f"> **Published:** {published_at.strftime('%Y-%m-%d')}")
    return "\n".join(header_lines) + "\n\n" + body_md


def _parse_feed_date(entry) -> datetime | None:
    for attr in ("published_parsed", "updated_parsed"):
        parsed = entry.get(attr)
        if parsed:
            try:
                return datetime.fromtimestamp(mktime(parsed), tz=timezone.utc)
            except Exception:
                continue
    return None
