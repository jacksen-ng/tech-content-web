"""Focused checks for the tool-facts guardrail (spec-010 / roadmap Phase 0).

Dependency-free by design: no pytest is installed in this image. Run with
`docker compose run --rm -T backend python -m tests.test_tool_facts`. Each check
is a plain assert; the __main__ runner prints one PASS line per check and raises
on the first failure so the container exits non-zero.

Scope: every fact row is well-formed and carries an official source + verification
date; the known-critical vendor attributions are correct; aliases resolve; the
TOOL_FACTS name set stays in sync with workflow._guess_tools (guards the F5 drift
risk without consolidating); and the rendered block plus all three system prompts
assemble with the block present even when no evidence is gathered.
"""

import re
from string import Formatter

from agents.prompts import (
    CONTENT_ADVICE_SYSTEM_PROMPT,
    CONTENT_GENERATION_SYSTEM_PROMPT,
    MAIN_SYSTEM_PROMPT,
)
from agents.tool_facts import TOOL_FACTS, build_tool_facts_block
from agents.workflow import _guess_tools

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check_rows_well_formed() -> None:
    assert TOOL_FACTS, "TOOL_FACTS is empty"
    for fact in TOOL_FACTS:
        assert fact.name and fact.vendor and fact.definition, fact
        assert fact.source_url.startswith("https://"), fact.source_url
        assert _ISO_DATE.match(fact.verified_at), fact.verified_at


def check_critical_attributions() -> None:
    by_name = {fact.name: fact for fact in TOOL_FACTS}
    assert by_name["Claude Code"].vendor == "Anthropic"
    assert by_name["Codex"].vendor == "OpenAI"
    assert by_name["ChatGPT"].vendor == "OpenAI"
    assert "Cognition" in by_name["Windsurf"].vendor
    assert by_name["Devin"].vendor == "Cognition"
    assert "Antigravity" in by_name["Gemini CLI"].definition


def check_aliases_resolve() -> None:
    by_name = {fact.name: fact for fact in TOOL_FACTS}
    assert "OpenAI Codex" in by_name["Codex"].aliases
    assert "Codeium" in by_name["Windsurf"].aliases
    assert "Copilot" in by_name["GitHub Copilot"].aliases


def check_name_set_in_sync_with_guess_tools() -> None:
    all_names_text = " ".join(fact.name for fact in TOOL_FACTS)
    detected = set(_guess_tools(all_names_text))
    fact_names = {fact.name for fact in TOOL_FACTS}
    assert detected == fact_names, f"drift: guess_tools={detected} facts={fact_names}"


def check_block_content() -> None:
    block = build_tool_facts_block()
    assert block.strip()
    for fact in TOOL_FACTS:
        assert fact.name in block and fact.vendor in block, fact.name
    assert "提供元は要確認" in block
    assert "より新しい確定情報があれば" in block
    assert _latest_verified() in block
    assert "唯一の正解" not in block


def check_all_prompts_assemble_with_block() -> None:
    for template in (
        CONTENT_GENERATION_SYSTEM_PROMPT,
        CONTENT_ADVICE_SYSTEM_PROMPT,
        MAIN_SYSTEM_PROMPT,
    ):
        fields = {name for _, name, _, _ in Formatter().parse(template) if name}
        kwargs = {name: "" for name in fields}
        kwargs["tool_facts_block"] = build_tool_facts_block()
        kwargs["evidence_block"] = ""
        assembled = template.format(**kwargs)
        assert "Claude Code" in assembled and "Anthropic" in assembled
        assert "Cognition" in assembled


def _latest_verified() -> str:
    return max(fact.verified_at for fact in TOOL_FACTS)


_CHECKS = [
    check_rows_well_formed,
    check_critical_attributions,
    check_aliases_resolve,
    check_name_set_in_sync_with_guess_tools,
    check_block_content,
    check_all_prompts_assemble_with_block,
]


def main() -> None:
    for check in _CHECKS:
        check()
        print(f"PASS: {check.__name__}")
    print(f"ALL {len(_CHECKS)} TOOL-FACTS CHECKS PASSED")


if __name__ == "__main__":
    main()
