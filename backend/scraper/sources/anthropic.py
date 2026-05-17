"""Anthropic blog scraper (news, engineering, research).

Anthropic's site does not expose RSS for these sections, so we parse the
embedded next.js JSON payload directly from each section's index page,
then fetch each post's HTML and convert to markdown.

Ported from `ai-news/src/sources/anthropic.py` with the original regex
patterns retained.
"""

import logging
import re
from datetime import datetime, timedelta, timezone

import httpx

from core.config import settings
from scraper.sources.base import RawPost, fetch_body_as_markdown

log = logging.getLogger(__name__)

POST_TYPES = ("post", "engineeringArticle", "researchArticle")
SECTIONS = ("news", "engineering", "research")


class AnthropicSource:
    name = "anthropic"

    def fetch_posts(self) -> list[RawPost]:
        posts: list[RawPost] = []
        for section in SECTIONS:
            posts.extend(self._fetch_section(section))
        return posts

    def _fetch_section(self, section: str) -> list[RawPost]:
        index_url = f"https://www.anthropic.com/{section}"
        try:
            response = httpx.get(
                index_url,
                timeout=30,
                follow_redirects=True,
                headers={"User-Agent": settings.USER_AGENT},
            )
            response.raise_for_status()
            html = response.text
        except Exception as exc:
            log.warning(f"anthropic: failed to fetch {section} index: {exc}")
            return []

        items = self._parse_index(html, section)
        cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.SCRAPE_CUTOFF_HOURS)
        items = [i for i in items if i.get("published") and i["published"] >= cutoff]
        items.sort(key=lambda i: i["published"], reverse=True)
        items = items[: settings.MAX_ARTICLES_PER_SOURCE]

        out: list[RawPost] = []
        for it in items:
            try:
                body_md = fetch_body_as_markdown(it["url"])
            except Exception as exc:
                log.warning(f"anthropic: body fetch failed for {it['url']}: {exc}")
                continue
            out.append(
                RawPost(
                    source=self.name,
                    url=it["url"],
                    title=it["title"],
                    body_md=body_md,
                    published_at=it["published"],
                    scraped_at=datetime.now(timezone.utc),
                )
            )
        return out

    def _parse_index(self, html: str, section: str) -> list[dict]:
        type_alt = "|".join(POST_TYPES)
        splitter = re.compile(rf'\\"_type\\":\\"(?:{type_alt})\\"')
        blocks = splitter.split(html)[1:]
        seen: set[str] = set()
        results: list[dict] = []
        for block in blocks:
            chunk = block[:4000]
            slug_m = re.search(
                r'\\"slug\\":\{\\"_type\\":\\"slug\\",\\"current\\":\\"([^\\"]+)\\"',
                chunk,
            )
            title_m = re.search(r'\\"title\\":\\"([^\\"]+)\\"', chunk)
            if not slug_m or not title_m:
                continue
            slug = slug_m.group(1)
            if slug in seen:
                continue
            seen.add(slug)
            pub_m = re.search(r'\\"publishedOn\\":\\"([^\\"]+)\\"', chunk)
            published = _parse_date(pub_m.group(1)) if pub_m else None
            results.append(
                {
                    "slug": slug,
                    "title": _unescape(title_m.group(1)).strip(),
                    "url": f"https://www.anthropic.com/{section}/{slug}",
                    "published": published,
                }
            )
        return results


def _parse_date(value: str) -> datetime | None:
    for fmt in ("%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(value, fmt)
            return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _unescape(value: str) -> str:
    return value.replace("\\n", " ").replace("\\\"", '"').replace("\\/", "/")
