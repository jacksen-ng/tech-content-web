# Fallback — tool-facts guardrail

- **Spec:** 010-tool-facts-guardrail

## Blast radius
Prompt assembly only. The change adds one always-on block to three system prompts
(`CONTENT_GENERATION_SYSTEM_PROMPT`, `CONTENT_ADVICE_SYSTEM_PROMPT`, `MAIN_SYSTEM_PROMPT`), one new
data module, and one dependency-free test module. It does not touch routes, the agent loop, the
grounding gate, `web_search`, sessions, or deploy config. No data migration, no schema change, no
new dependency.

## Primary risk
A **wrong table row** would inject an authoritative-looking incorrect fact — worse than today's
free-form hallucination, because the prompt frames it as ground truth. Controls: every row was
**web-verified** at the gate with a recorded `source_url` + `verified_at` (2026-07-10); definitions
are neutral (no model/price/capability claims, which drift fastest); the block states its verified
date; and the hard rule yields to fresher grounded evidence on conflict. Residual: `verified_at` only
signals staleness — it does not refresh the fact. The durable fix is roadmap **Phase 1** (always
ground factual draft claims); until then, fast-moving rows (Windsurf, Cursor, Gemini CLI) rely on
neutral wording + the evidence-priority rule.

## Detection signals
- Generated articles still show vendor-attribution errors (guardrail ineffective), OR show a NEW
  wrong attribution matching a bad table row (bad data).
- `KeyError` / `IndexError` at prompt `.format(...)` time → placeholder/format mismatch between
  `prompts.py` and the `content_agent.py` call sites.
- Noticeable article-length or token regression from the added block (should be negligible).

## Rollback procedure
1. **Fast disable (no revert):** make `build_tool_facts_block()` return `""`. The `{tool_facts_block}`
   placeholder then renders empty; behavior returns to pre-change. One-line, safe.
2. **Full revert:** `git revert` the two-slice commit range. The feature is additive and isolated,
   so revert is clean and restores the exact prior prompts. (Every git action here is per-action
   approval — dead rule.)
3. No data reversal needed (no persistence touched). No Cloud Run redeploy needed unless the change
   was already deployed; if so, redeploy the previous backend revision via the standard
   deploy-backend workflow.

## Future hardening (not in v1)
A deterministic **post-generation validator**: scan the generated Markdown for known tool names
adjacent to a wrong vendor (using the same `TOOL_FACTS` table) and flag/repair before returning.
Stronger than a prompt rule against a weak model, but more surface; deferred to keep v1 demo-ready.
