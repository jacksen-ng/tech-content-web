"""Run all configured sources in sequence and persist to object storage."""

import logging

from scraper import storage
from scraper.sources.anthropic import AnthropicSource
from scraper.sources.claude_docs import ClaudeDocsSource
from scraper.sources.google_developers import GoogleDevelopersSource
from scraper.sources.google_opensource import GoogleOpenSourceSource
from scraper.sources.openai_blog import OpenAIBlogSource
from scraper.sources.openai_codex import OpenAICodexSource

log = logging.getLogger(__name__)

SOURCES = [
    AnthropicSource,
    ClaudeDocsSource,
    OpenAICodexSource,
    OpenAIBlogSource,
    GoogleDevelopersSource,
    GoogleOpenSourceSource,
]


def run_all() -> dict:
    total_fetched = 0
    total_saved = 0
    failures: list[str] = []

    for source_cls in SOURCES:
        source = source_cls()
        log.info(f"running source: {source.name}")
        try:
            posts = source.fetch_posts()
        except Exception as exc:
            log.exception(f"source {source.name} crashed: {exc}")
            failures.append(source.name)
            continue
        total_fetched += len(posts)
        for post in posts:
            try:
                storage.save_post(post)
                total_saved += 1
            except Exception as exc:
                log.exception(f"save failed for {post.url}: {exc}")

    return {
        "fetched": total_fetched,
        "saved": total_saved,
        "failures": failures,
    }
