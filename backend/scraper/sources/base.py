"""RawPost dataclass, Source protocol, and shared source base classes.

A source's `fetch_posts()` returns RawPost objects with `body_md`
already populated. For RSS-backed sources this means a second per-item
HTTP fetch (RSS feeds typically only carry summaries); for HTML-scraped
sources, body extraction happens in the same pass; for llms.txt-backed
sources, the source publishes raw markdown at known URLs and no
conversion is needed.

This file hosts three reusable base classes so publisher-specific
modules stay tiny:

- `RSSSource` — for sources fronted by an RSS feed (OpenAI, DeepMind)
- `LlmsTxtSource` — for docs sites that publish an `llms.txt` index
  pointing to `.md` twins (Claude Docs, OpenAI Codex)
- (anthropic.py keeps its own implementation because its index page is
  next.js HTML with a custom regex extractor)

`wrap_with_source_header` prepends a blockquote pointing back at the
original URL so a reader of body_md can always trace it to its source
without needing to also open the JSON envelope.
"""

import logging
import re
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from time import mktime
from typing import Protocol
from urllib.parse import urlparse

import feedparser
import httpx
from markdownify import markdownify

from core import object_store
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


def default_slug_from_url(url: str) -> str:
    """Slug = last path segment of the URL, sanitized to safe chars.

    Shared between storage.save_post (when RawPost.slug is None) and the
    dedup filter in sources that do not override slug logic (RSSSource,
    AnthropicSource). Must stay byte-for-byte identical with what
    storage.save_post writes, otherwise dedup will miss matches.
    """

    path = urlparse(url).path.rstrip("/")
    slug = path.rsplit("/", 1)[-1] or "index"
    slug = re.sub(r"[^a-zA-Z0-9._-]", "-", slug)
    return slug[:120]


class RSSSource:
    """Base class for RSS-backed sources. Subclass and set name + feed_url.

    Subclasses can override `get_max_articles` and `get_cutoff_hours` for
    publishers that need different limits than the global defaults
    (e.g. low-frequency blogs where the 7-day cutoff hides everything).
    """

    name: str = ""
    feed_url: str = ""

    def get_max_articles(self) -> int:
        return settings.MAX_ARTICLES_PER_SOURCE

    def get_cutoff_hours(self) -> int | None:
        return settings.SCRAPE_CUTOFF_HOURS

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

        max_articles = self.get_max_articles()
        cutoff_hours = self.get_cutoff_hours()
        cutoff = (
            datetime.now(timezone.utc) - timedelta(hours=cutoff_hours)
            if cutoff_hours is not None
            else None
        )

        candidates: list[tuple[str, str, datetime | None]] = []
        for entry in feed.entries:
            published = _parse_feed_date(entry)
            if cutoff and published and published < cutoff:
                continue
            url = entry.get("link", "").strip()
            title = entry.get("title", "").strip()
            if not url or not title:
                continue
            candidates.append((url, title, published))

        seen_slugs = object_store.list_slugs(self.name)
        fresh = [c for c in candidates if default_slug_from_url(c[0]) not in seen_slugs]
        fresh = fresh[:max_articles]
        log.info(
            f"{self.name}: feed has {len(feed.entries)} entries, "
            f"{len(candidates)} after cutoff, {len(fresh)} new after dedup"
        )

        out: list[RawPost] = []
        for url, title, published in fresh:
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


_INDEX_LINE_RE = re.compile(r"^\s*-\s*\[([^\]]+)\]\((https?://[^)]+)\)")


class LlmsTxtSource:
    """Base for sources fronted by a `llms.txt` index of `.md` pages.

    Subclasses set `name`, `index_url`, `url_pattern` (regex used to
    filter URLs from the index), and optionally `enabled_flag` (a
    settings attribute name) and `slug_strip_prefix_parts` (how many
    leading path segments to drop when computing the object slug).

    The stored RawPost.url is the human-readable URL (the `.md` suffix
    is stripped) so clicking the link opens the rendered docs page.
    """

    name: str = ""
    index_url: str = ""
    url_pattern: re.Pattern = re.compile(r"$^")
    enabled_flag: str | None = None
    slug_strip_prefix_parts: int = 0

    def fetch_posts(self) -> list[RawPost]:
        if self.enabled_flag and not getattr(settings, self.enabled_flag, True):
            log.info(f"{self.name}: disabled via {self.enabled_flag}")
            return []
        try:
            entries = self._fetch_index()
        except Exception as exc:
            log.warning(f"{self.name}: index fetch failed: {exc}")
            return []

        seen_slugs = object_store.list_slugs(self.name)
        fresh = [(t, u) for t, u in entries if self._slug_for(u) not in seen_slugs]
        log.info(
            f"{self.name}: index has {len(entries)} entries, "
            f"{len(fresh)} new after dedup"
        )

        out: list[RawPost] = []
        scraped_at = datetime.now(timezone.utc)
        for title, md_url in fresh:
            try:
                body_md = fetch_raw_text(md_url)
            except RateLimitedError as exc:
                log.error(f"{self.name}: stopping after rate-limit: {exc}")
                break
            except Exception as exc:
                log.warning(f"{self.name}: fetch failed for {md_url}: {exc}")
                continue
            human_url = md_url.removesuffix(".md")
            body_md = wrap_with_source_header(body_md, human_url, None)
            out.append(
                RawPost(
                    source=self.name,
                    url=human_url,
                    title=title,
                    body_md=body_md,
                    published_at=None,
                    scraped_at=scraped_at,
                    slug=self._slug_for(md_url),
                )
            )
        return out

    def _fetch_index(self) -> list[tuple[str, str]]:
        response = httpx.get(
            self.index_url,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": settings.USER_AGENT},
        )
        if response.status_code in (429, 403):
            raise RateLimitedError(f"status {response.status_code} on {self.index_url}")
        response.raise_for_status()

        results: list[tuple[str, str]] = []
        seen: set[str] = set()
        for line in response.text.splitlines():
            m = _INDEX_LINE_RE.match(line)
            if not m:
                continue
            title = m.group(1).strip()
            url = m.group(2).strip()
            if not self.url_pattern.fullmatch(url):
                continue
            if url in seen:
                continue
            seen.add(url)
            results.append((title, url))
        return results

    def _slug_for(self, md_url: str) -> str:
        path = urlparse(md_url).path.removesuffix(".md")
        parts = path.strip("/").split("/")
        keep = parts[self.slug_strip_prefix_parts:] if self.slug_strip_prefix_parts else parts
        slug = "-".join(keep) if keep else "index"
        slug = re.sub(r"[^a-zA-Z0-9._-]", "-", slug)
        return slug[:120] or "index"


class SitemapSource:
    """Base for sources fronted only by a sitemap.xml (no RSS / no llms.txt).

    The implementation transparently handles two sitemap shapes:

    - `<sitemapindex>` whose `<sitemap><loc>` entries point at child
      sitemaps. We recurse into each child.
    - `<urlset>` whose `<url><loc>` entries point at actual content
      pages. We filter these by `url_pattern`.

    Sitemaps are assumed to be in newest-first order (which is the
    convention for Blogger and most CMS-generated sitemaps); we slice
    the first `max_articles` URLs after filtering.

    For each surviving URL we fetch the HTML, convert it to markdown
    (noisy because nav and footer come along — accepted for v1), and
    derive a title from the first `# ...` heading in the markdown.
    """

    name: str = ""
    sitemap_url: str = ""
    url_pattern: re.Pattern = re.compile(r"$^")
    max_articles: int = 30
    enabled_flag: str | None = None

    def fetch_posts(self) -> list[RawPost]:
        if self.enabled_flag and not getattr(settings, self.enabled_flag, True):
            log.info(f"{self.name}: disabled via {self.enabled_flag}")
            return []
        if not self.sitemap_url:
            raise ValueError(f"{self.name}: sitemap_url not configured")
        try:
            urls = self._expand(self.sitemap_url)
        except Exception as exc:
            log.warning(f"{self.name}: sitemap fetch failed: {exc}")
            return []
        urls = urls[: self.max_articles]

        seen_slugs = object_store.list_slugs(self.name)
        fresh = [u for u in urls if self._slug_for(u) not in seen_slugs]
        log.info(
            f"{self.name}: sitemap discovered {len(urls)} URLs (capped at {self.max_articles}), "
            f"{len(fresh)} new after dedup"
        )

        out: list[RawPost] = []
        scraped_at = datetime.now(timezone.utc)
        for url in fresh:
            try:
                body_md = fetch_body_as_markdown(url)
            except RateLimitedError as exc:
                log.error(f"{self.name}: stopping after rate-limit: {exc}")
                break
            except Exception as exc:
                log.warning(f"{self.name}: body fetch failed for {url}: {exc}")
                continue
            title = _title_from_markdown(body_md, url)
            body_md = wrap_with_source_header(body_md, url, None)
            out.append(
                RawPost(
                    source=self.name,
                    url=url,
                    title=title,
                    body_md=body_md,
                    published_at=None,
                    scraped_at=scraped_at,
                    slug=self._slug_for(url),
                )
            )
        return out

    def _expand(self, sitemap_url: str) -> list[str]:
        response = httpx.get(
            sitemap_url,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": settings.USER_AGENT},
        )
        if response.status_code in (429, 403):
            raise RateLimitedError(f"status {response.status_code} on {sitemap_url}")
        response.raise_for_status()
        text = response.text
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", text)
        if "<sitemapindex" in text:
            collected: list[str] = []
            for child in locs:
                collected.extend(self._expand(child))
            return collected
        return [url for url in locs if self.url_pattern.fullmatch(url)]

    def _slug_for(self, url: str) -> str:
        path = urlparse(url).path.rstrip("/")
        last = path.rsplit("/", 1)[-1] or "index"
        last = last.removesuffix(".html")
        slug = re.sub(r"[^a-zA-Z0-9._-]", "-", last)
        return slug[:120] or "index"


def _title_from_markdown(body_md: str, fallback_url: str) -> str:
    for line in body_md.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()[:200]
    path = urlparse(fallback_url).path.rstrip("/")
    last = path.rsplit("/", 1)[-1] or "index"
    return last.removesuffix(".html").replace("-", " ").title()
