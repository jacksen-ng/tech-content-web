"""Google Open Source blog scraper (sitemap-backed).

`opensource.googleblog.com` does not expose an RSS feed (all common
feed URLs return 404), so we drive off the sitemap. The sitemap is a
`<sitemapindex>` with two child pages; each child contains hundreds of
`<url>` entries in newest-first order. `SitemapSource` recurses into
the index automatically.

The url pattern matches Blogger's canonical post URLs of the form
`/YYYY/MM/<slug>.html` — this excludes label / archive / static pages.
We cap at 30 most recent posts per run.
"""

import re

from scraper.sources.base import SitemapSource


class GoogleOpenSourceSource(SitemapSource):
    name = "google-opensource"
    sitemap_url = "https://opensource.googleblog.com/sitemap.xml"
    url_pattern = re.compile(
        r"https://opensource\.googleblog\.com/\d{4}/\d{2}/[^/]+\.html"
    )
    max_articles = 30
