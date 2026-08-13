"""Anthropic blog scraper (news, engineering, research).

Anthropic does not expose RSS for these sections, so we parse the
embedded next.js JSON payload directly from each section's index page,
then fetch each post's HTML and convert to markdown.

For body extraction we first probe `<post-url>.md` — Claude Docs uses
this convention, and if Anthropic ever adopts it we get clean markdown
for free. Falls back to scraping the rendered HTML otherwise.

Ported from `ai-news/src/sources/anthropic.py`; uses Anthropic-specific
limits from settings (ANTHROPIC_MAX_ARTICLES, ANTHROPIC_CUTOFF_HOURS)
rather than the global RSS-source defaults.
"""

import logging
import re
from datetime import datetime, timedelta, timezone

import httpx

from core import object_store
from core.config import settings
from scraper.sources.base import (
    RateLimitedError,
    RawPost,
    default_slug_from_url,
    fetch_body_as_markdown,
    fetch_raw_text,
    wrap_with_source_header,
)

log = logging.getLogger(__name__)

POST_TYPES = ("post", "engineeringArticle", "researchArticle")
SECTIONS = ("news", "engineering", "research")


class AnthropicSource:
    name = "anthropic"

    def fetch_posts(self) -> list[RawPost]:
        seen_slugs = object_store.list_slugs(self.name)
        posts: list[RawPost] = []
        for section in SECTIONS:
            try:
                posts.extend(self._fetch_section(section, seen_slugs))
            except RateLimitedError as exc:
                log.error(f"anthropic: stopping after rate-limit on {section}: {exc}")
                break
        return posts

    def _fetch_section(self, section: str, seen_slugs: set[str]) -> list[RawPost]:
        index_url = f"https://www.anthropic.com/{section}"
        try:
            response = httpx.get(
                index_url,
                timeout=30,
                follow_redirects=True,
                headers={"User-Agent": settings.USER_AGENT},
            )
            if response.status_code in (429, 403):
                raise RateLimitedError(f"status {response.status_code} on {index_url}")
            response.raise_for_status()
            html = response.text
        except RateLimitedError:
            raise
        except Exception as exc:
            log.warning(f"anthropic: failed to fetch {section} index: {exc}")
            return []

        items = self._parse_index(html, section)

        if settings.ANTHROPIC_CUTOFF_HOURS is not None:
            cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.ANTHROPIC_CUTOFF_HOURS)
            items = [i for i in items if i.get("published") and i["published"] >= cutoff]

        items.sort(
            key=lambda i: i.get("published") or datetime.min.replace(tzinfo=timezone.utc),
            reverse=True,
        )
        items = items[: settings.ANTHROPIC_MAX_ARTICLES]

        fresh = [it for it in items if default_slug_from_url(it["url"]) not in seen_slugs]
        log.info(
            f"anthropic[{section}]: {len(items)} candidates, {len(fresh)} new after dedup"
        )

        out: list[RawPost] = []
        for it in fresh:
            try:
                body_md = _fetch_post_body(it["url"])
            except RateLimitedError:
                raise
            except Exception as exc:
                log.warning(f"anthropic: body fetch failed for {it['url']}: {exc}")
                continue
            body_md = wrap_with_source_header(body_md, it["url"], it.get("published"))
            out.append(
                RawPost(
                    source=self.name,
                    url=it["url"],
                    title=it["title"],
                    body_md=body_md,
                    published_at=it.get("published"),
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


def _fetch_post_body(url: str) -> str:
    md_url = f"{url}.md"
    try:
        return fetch_raw_text(md_url)
    except RateLimitedError:
        raise
    except Exception:
        return fetch_body_as_markdown(url)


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
