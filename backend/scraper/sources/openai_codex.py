"""OpenAI Codex documentation scraper.

Behavior is provided by `LlmsTxtSource`. OpenAI publishes a
Codex-specific llms.txt index at
https://developers.openai.com/codex/llms.txt and serves a `.md` twin
for every Codex doc page, explicitly inviting AI tools to ingest those
URLs directly. We point the base at those URLs and limit URL matching
to the `/codex/` prefix so unrelated developer docs are not pulled.
"""

import re

from scraper.sources.base import LlmsTxtSource


class OpenAICodexSource(LlmsTxtSource):
    name = "openai-codex"
    index_url = "https://developers.openai.com/codex/llms.txt"
    url_pattern = re.compile(r"https://developers\.openai\.com/codex/[^)]+\.md")
    enabled_flag = "OPENAI_CODEX_ENABLED"
    slug_strip_prefix_parts = 1
