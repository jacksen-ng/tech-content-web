"""OpenAI Developers blog scraper (sitemap-backed, AI-coding whitelist).

This is the *blog* half of `developers.openai.com`, distinct from the
`openai-codex` source which ingests the `/codex/` documentation via its
llms.txt index. The blog has no `.md` twins, so we drive off the site
sitemap and convert each article's HTML to markdown.

`SitemapSource` recurses into the `<sitemapindex>` automatically, so we
point at `/sitemap-index.xml` and let it descend into `sitemap-0.xml`.

The url pattern is an explicit slug whitelist of the AI-coding /
vibe-coding / harness-engineering articles (Codex, skills, agents,
evals). A content-keyword filter (e.g. the `is_vibe_coding` flag) is
unreliable here: `SitemapSource` converts the full page HTML, so the
body carries the site nav, which itself mentions "Codex", "Agents",
"API" — that makes every post look on-topic and lets audio/realtime/API
posts slip through. The slug whitelist is the robust gate. Revisit it
periodically as new on-topic blog posts ship.

Whitelisted article URLs carry a trailing slash today; the pattern
tolerates a slash-less form too (`/?`) so a future sitemap format change
does not silently match nothing. Trailing-slash URLs 308-redirect, and
`fetch_body_as_markdown` follows redirects, so the canonical article
HTML is fetched transparently.
"""

import re

from scraper.sources.base import SitemapSource

_AI_CODING_SLUGS = (
    "building-frontend-uis-with-codex-and-figma",
    "codex-at-devday",
    "codex-for-documentation-dagster",
    "eval-skills",
    "run-long-horizon-tasks-with-codex",
    "skills-agents-sdk",
    "skills-shell-tips",
    "skyscanner-codex-jetbrains-mcp",
)


class OpenAIBlogSource(SitemapSource):
    name = "openai-blog"
    sitemap_url = "https://developers.openai.com/sitemap-index.xml"
    url_pattern = re.compile(
        r"https://developers\.openai\.com/blog/(?:"
        + "|".join(_AI_CODING_SLUGS)
        + r")/?"
    )
    enabled_flag = "OPENAI_BLOG_ENABLED"
