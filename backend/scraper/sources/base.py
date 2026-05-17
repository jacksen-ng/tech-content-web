"""RawPost dataclass, Source protocol, and shared RSS source class.

A source's `fetch_posts()` is responsible for returning RawPost objects
with `body_md` already populated. For RSS-backed sources this means a
second per-item HTTP fetch (RSS feeds typically only carry summaries);
for HTML-scraped sources, body extraction happens in the same pass.

The RSSSource base class implements the RSS pattern so individual
publisher modules (openai.py, deepmind.py) reduce to a 3-line subclass.
"""

import logging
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
            except Exception as exc:
                log.warning(f"{self.name}: body fetch failed for {url}: {exc}")
                continue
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


def fetch_body_as_markdown(url: str) -> str:
    """GET the article URL and convert the response HTML to markdown."""

    response = httpx.get(
        url,
        timeout=30,
        follow_redirects=True,
        headers={"User-Agent": settings.USER_AGENT},
    )
    response.raise_for_status()
    return markdownify(response.text, heading_style="ATX").strip()


def _parse_feed_date(entry) -> datetime | None:
    for attr in ("published_parsed", "updated_parsed"):
        parsed = entry.get(attr)
        if parsed:
            try:
                return datetime.fromtimestamp(mktime(parsed), tz=timezone.utc)
            except Exception:
                continue
    return None
