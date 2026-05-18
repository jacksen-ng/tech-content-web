"""Claude Code documentation scraper.

Behavior is provided by `LlmsTxtSource`. Anthropic publishes a
structured llms.txt index at https://code.claude.com/docs/llms.txt and
serves a `.md` twin for every doc page, so we just point the base at
those URLs.
"""

import re

from scraper.sources.base import LlmsTxtSource


class ClaudeDocsSource(LlmsTxtSource):
    name = "claude-docs"
    index_url = "https://code.claude.com/docs/llms.txt"
    url_pattern = re.compile(r"https://code\.claude\.com/docs/en/[^)]+\.md")
    enabled_flag = "CLAUDE_DOCS_ENABLED"
    slug_strip_prefix_parts = 2
