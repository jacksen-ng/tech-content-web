# Implementation — tool-facts guardrail (roadmap Phase 0)

- **Spec:** 010-tool-facts-guardrail
- **Proposed branch:** `fix/tool-facts-guardrail` (branch creation is a git action — per-action approval)
- **Touched surfaces (Routing):** tcw-backend — `agents/tool_facts.py` (new), `agents/prompts.py`,
  `agents/content_agent.py`, `agents/main_agent.py`, `tests/test_tool_facts.py` (new) + `tests/__init__.py`.

## Web-verified tool-facts table (verified 2026-07-10)
| Tool | Vendor | Aliases | Source | Note |
|---|---|---|---|---|
| Claude Code | Anthropic | — | claude.com/product/claude-code | stable |
| Cursor | Anysphere | — | cursor.com | neutral wording; ignored an unconfirmed 2026 SpaceX/xAI acquisition rumor |
| GitHub Copilot | GitHub（Microsoft 傘下） | Copilot | github.com/features/copilot | stable |
| Codex | OpenAI | OpenAI Codex | openai.com/codex | distinct from Copilot |
| ChatGPT | OpenAI | — | openai.com/chatgpt | stable |
| Gemini CLI | Google | — | developers.googleblog.com/…gemini-cli-to-antigravity-cli/ | **corrected**: records Antigravity CLI transition |
| Cline | オープンソース（Cline, Apache-2.0） | — | github.com/cline/cline | OSS |
| Windsurf | **Cognition**（旧 Codeium） | Codeium | cognition.com/blog/windsurf | **corrected** from "旧 Codeium" only (Cognition acquired Windsurf 2025-07) |
| Devin | Cognition | — | cognition.com/blog/introducing-devin | stable |

Verification: each moving/uncertain row confirmed via web search at the gate (Windsurf→Cognition:
Cognition blog + TechCrunch 2025-07-14; Gemini CLI→Antigravity: official Google Developers blog,
2026-05-19, retire 2026-06-18; Devin→Cognition; Cursor→Anysphere). Definitions kept neutral — no
model/price/capability/superiority claims.

## Slice 1 — the facts module
`backend/agents/tool_facts.py`: `ToolFact` dataclass (`name, vendor, definition, source_url,
verified_at, aliases`), `TOOL_FACTS` list (above), and `@lru_cache` `build_tool_facts_block()`
rendering a JA block = header (with latest `verified_at`) + one `- name（別名…）（提供元: vendor）:
definition` line per tool + the hard rule. Hard rule encodes: table-as-basis but evidence-wins-on-
conflict (F3); alias read-through; confident-else-hedge for non-listed tools (F1, not blanket);
no tool conflation. No inline comments; docstrings only; f-strings; snake_case.

## Slice 2 — wire into all three prompts (always-on)
- `agents/prompts.py`: `{tool_facts_block}` placeholder added after `{evidence_block}` in
  `CONTENT_GENERATION_SYSTEM_PROMPT` and `CONTENT_ADVICE_SYSTEM_PROMPT`, and after
  `{publisher_block}` in `MAIN_SYSTEM_PROMPT` (F4 — conversational path where vendor questions
  are most common). Independent of `{evidence_block}` so it renders when evidence is empty.
- `agents/content_agent.py`: import + pass `tool_facts_block=build_tool_facts_block()` in both
  `.format(...)` (already wired in the initial slice).
- `agents/main_agent.py`: import `build_tool_facts_block`; pass the kwarg in the `MAIN_SYSTEM_PROMPT.format(...)` at :524.
- Grounding gate, `KnowledgeAgent`, `web_search` untouched (that reconciliation is roadmap Phase 1).

## Slice 3 — the test module
`backend/tests/test_tool_facts.py` (+ `tests/__init__.py`): dependency-free `__main__` runner
(no pytest). Checks: rows well-formed (https source + ISO date), critical attributions, alias
resolution, `TOOL_FACTS` name-set == `_guess_tools` recognition (F5 drift guard without consolidating),
block content (verified date present, hedge wording present, old blanket 「唯一の正解」 absent), and
assembly of all three system prompts with the block present + evidence empty. Run:
`docker compose run --rm -T backend python -m tests.test_tool_facts`.

## Deviation log
- Scope expanded from the initial minimal always-on table to roadmap Phase 0 (aliases / source_url /
  verified_at / corrected facts / conversational-prompt coverage / test module). Approved by the user
  as reconciliation Option A after the roadmap review; requirement.md and this file updated to match.
