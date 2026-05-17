"""Google DeepMind blog scraper (RSS-backed)."""

from scraper.sources.base import RSSSource


class DeepMindSource(RSSSource):
    name = "deepmind"
    feed_url = "https://deepmind.google/blog/rss.xml"
