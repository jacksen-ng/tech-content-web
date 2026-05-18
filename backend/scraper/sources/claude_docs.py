"""Claude Code documentation scraper.

Discovers all English doc pages from the LLM-friendly index at
https://code.claude.com/docs/llms.txt, then fetches the `.md` variant
of each page to get the raw markdown source. Avoids HTML scraping
entirely — the served markdown is already clean.

The URL stored on each RawPost is the human-readable URL (no .md
suffix) so that following the link opens the rendered docs page.
"""

import logging
import re
from datetime import datetime, timezone
from urllib.parse import urlparse

import httpx

from core.config import settings
from scraper.sources.base import (
    RateLimitedError,
    RawPost,
    fetch_raw_text,
    wrap_with_source_header,
)

log = logging.getLogger(__name__)

LLMS_TXT_URL = "https://code.claude.com/docs/llms.txt"
INDEX_LINE_RE = re.compile(
    r"^\s*-\s*\[([^\]]+)\]\((https://code\.claude\.com/docs/en/[^)]+\.md)\)"
)


class ClaudeDocsSource:
    name = "claude-docs"

    def fetch_posts(self) -> list[RawPost]:
        if not settings.CLAUDE_DOCS_ENABLED:
            log.info("claude-docs: disabled via CLAUDE_DOCS_ENABLED")
            return []
        try:
            entries = self._fetch_index()
        except Exception as exc:
            log.warning(f"claude-docs: index fetch failed: {exc}")
            return []
        log.info(f"claude-docs: index has {len(entries)} entries")

        out: list[RawPost] = []
        scraped_at = datetime.now(timezone.utc)
        for title, md_url in entries:
            try:
                body_md = fetch_raw_text(md_url)
            except RateLimitedError as exc:
                log.error(f"claude-docs: stopping after rate-limit: {exc}")
                break
            except Exception as exc:
                log.warning(f"claude-docs: fetch failed for {md_url}: {exc}")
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
                    slug=_slug_from_md_url(md_url),
                )
            )
        return out

    def _fetch_index(self) -> list[tuple[str, str]]:
        response = httpx.get(
            LLMS_TXT_URL,
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": settings.USER_AGENT},
        )
        if response.status_code in (429, 403):
            raise RateLimitedError(f"status {response.status_code} on {LLMS_TXT_URL}")
        response.raise_for_status()
        results: list[tuple[str, str]] = []
        seen: set[str] = set()
        for line in response.text.splitlines():
            m = INDEX_LINE_RE.match(line)
            if not m:
                continue
            title = m.group(1).strip()
            url = m.group(2).strip()
            if url in seen:
                continue
            seen.add(url)
            results.append((title, url))
        return results


def _slug_from_md_url(md_url: str) -> str:
    path = urlparse(md_url).path
    path = path.removesuffix(".md")
    parts = path.strip("/").split("/")
    if len(parts) >= 3 and parts[0] == "docs":
        slug_parts = parts[2:]
    else:
        slug_parts = [parts[-1]] if parts else ["index"]
    slug = "-".join(slug_parts)
    slug = re.sub(r"[^a-zA-Z0-9._-]", "-", slug)
    return slug[:120] or "index"
