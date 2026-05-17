"""OpenAI blog scraper (RSS-backed)."""

from scraper.sources.base import RSSSource


class OpenAISource(RSSSource):
    name = "openai"
    feed_url = "https://openai.com/news/rss.xml"
