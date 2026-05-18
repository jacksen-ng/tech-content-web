"""Google Developers blog scraper (RSS-backed).

`developers.googleblog.com` publishes a standard RSS feed at
`/feeds/posts/default` carrying the 20 most recent posts. Content
heavily overlaps the AI-coding vertical the thesis specializes in
(Genkit, Agent Development Kit, Gemini, LiteRT, TPU inference, etc.),
so we pull all 20 with no time cutoff.
"""

from scraper.sources.base import RSSSource


class GoogleDevelopersSource(RSSSource):
    name = "google-developers"
    feed_url = "https://developers.googleblog.com/feeds/posts/default"

    def get_max_articles(self) -> int:
        return 20

    def get_cutoff_hours(self) -> int | None:
        return None
