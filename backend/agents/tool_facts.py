"""Authoritative vendor facts for the in-domain AI-coding tools.

The app specializes in a small, closed set of AI-coding tools. Their vendor
attribution is stable enough to lock in-context, but not permanent: ownership
and product status drift (spec-010 / roadmap Phase 0 caught Windsurf moving to
Cognition and Gemini CLI transitioning to Antigravity CLI). So each fact carries
an official `source_url` and a `verified_at` date, and the rendered block states
the verification date and yields to fresher grounded evidence when the two
conflict — the static table is a stopgap; the grounding gate is the durable fix.

`build_tool_facts_block()` renders these rows into an always-on Japanese
system-prompt block, injected independently of the grounding gate and of
`web_search`, so it locks names and vendors even when no evidence is gathered.
Facts are authoritative in-context ground truth, not a computed metric — the
block renders no quality number and does not touch the quality-number red line.

Facts are author-curated and web-verified at the spec gate; they are never
model-generated. Definitions are kept neutral — no model, price, capability, or
superiority claims — because those drift fastest. Canonical `name` values stay
aligned with `agents.workflow._guess_tools`.
"""

from dataclasses import dataclass, field
from functools import lru_cache


@dataclass
class ToolFact:
    name: str
    vendor: str
    definition: str
    source_url: str
    verified_at: str
    aliases: list[str] = field(default_factory=list)


TOOL_FACTS: list[ToolFact] = [
    ToolFact(
        name="Claude Code",
        vendor="Anthropic",
        definition="ターミナルや IDE 上で動くエージェント型のコーディングツール",
        source_url="https://claude.com/product/claude-code",
        verified_at="2026-07-10",
    ),
    ToolFact(
        name="Cursor",
        vendor="Anysphere",
        definition="AI を統合したコードエディタ（VS Code ベース）",
        source_url="https://cursor.com",
        verified_at="2026-07-10",
    ),
    ToolFact(
        name="GitHub Copilot",
        vendor="GitHub（Microsoft 傘下）",
        definition="IDE 内で使う AI コーディング支援",
        source_url="https://github.com/features/copilot",
        verified_at="2026-07-10",
        aliases=["Copilot"],
    ),
    ToolFact(
        name="Codex",
        vendor="OpenAI",
        definition="自然言語からコードを扱う OpenAI のコーディングエージェント。GitHub Copilot とは別物",
        source_url="https://openai.com/codex/",
        verified_at="2026-07-10",
        aliases=["OpenAI Codex"],
    ),
    ToolFact(
        name="ChatGPT",
        vendor="OpenAI",
        definition="汎用の対話 AI。コーディング用途にも使われる",
        source_url="https://openai.com/chatgpt",
        verified_at="2026-07-10",
    ),
    ToolFact(
        name="Gemini CLI",
        vendor="Google",
        definition="Google のターミナル向けエージェント型ツール。2026 年に Antigravity CLI への移行が発表されている",
        source_url="https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/",
        verified_at="2026-07-10",
    ),
    ToolFact(
        name="Cline",
        vendor="オープンソース（Cline, Apache-2.0）",
        definition="VS Code などで動くオープンソースのエージェント型コーディングツール",
        source_url="https://github.com/cline/cline",
        verified_at="2026-07-10",
    ),
    ToolFact(
        name="Windsurf",
        vendor="Cognition（旧 Codeium）",
        definition="AI を統合したコードエディタ",
        source_url="https://cognition.com/blog/windsurf",
        verified_at="2026-07-10",
        aliases=["Codeium"],
    ),
    ToolFact(
        name="Devin",
        vendor="Cognition",
        definition="自律型の AI ソフトウェアエンジニア",
        source_url="https://cognition.com/blog/introducing-devin",
        verified_at="2026-07-10",
    ),
]


def _latest_verified_at() -> str:
    return max(fact.verified_at for fact in TOOL_FACTS)


def _fact_line(fact: ToolFact) -> str:
    return f"- {fact.name}: 提供元は {fact.vendor}。{fact.definition}"


_RULE = """
【厳守ルール】
- 上記のツールの名称・提供元は、原則この一覧に従う。ただし、上記「取得済みの根拠」により新しい確定情報があれば、そちらを優先する（一覧は確認時点の情報であり、古くなる場合がある）。
- 別名は該当ツールに読み替える（例: OpenAI Codex → Codex、Copilot → GitHub Copilot、Codeium → Windsurf）。
- 一覧にないツールでも、提供元が確実に分かる場合は正しく書いてよい。確信が持てない場合は、学習データの記憶で提供元を補完せず「提供元は要確認」とぼかす。
- ツール同士を混同しない（例: Codex と GitHub Copilot は別物）。
"""


@lru_cache(maxsize=1)
def build_tool_facts_block() -> str:
    header = (
        f"\n【主要ツールの提供元（{_latest_verified_at()} 時点で確認）】\n"
        "以下は本分野の主要 AI コーディングツールと、その提供元（ベンダー）の確認済み情報です。"
        "名称・提供元を書くときの基準にしてください。\n"
    )
    lines = "\n".join(_fact_line(fact) for fact in TOOL_FACTS)
    return f"{header}\n{lines}\n{_RULE}"
