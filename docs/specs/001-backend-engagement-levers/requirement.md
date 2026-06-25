# Requirement — backend engagement levers in content prompts

- **Status:** approved <!-- draft | approved | implemented | superseded -->
- **Spec:** 001-backend-engagement-levers

## Problem / why now
The local Qiita variance study (`qiita-ai-coding-analysis/reports/results.md`) identified the
*content-controllable* structural factors associated with higher engagement in the AI-coding /
vibe-coding niche on Qiita — the home platform of this product's target audience. The chat
backend's content-generation and advice prompts today encode only publisher-structural hints
(Anthropic / OpenAI / Google English blogs) and have no niche-specific, engagement-oriented
editorial guidance. We want generated drafts and advice to reflect these associational levers,
expressed strictly as qualitative Japanese editorial heuristics — never as numbers, never as
causal promises.

## In scope
- A single niche-wide **engagement-levers editorial block** (Japanese, qualitative) injected into
  `CONTENT_GENERATION_SYSTEM_PROMPT` and `CONTENT_ADVICE_SYSTEM_PROMPT`.
- Content-controllable levers only, from the study:
  - Clear H2 sectioning — positive lever (encourage well-structured headings).
  - Code blocks — negative association; favor *purposeful* code tied to explanation, avoid filler code dumps.
  - External links — *not* an engagement signal in this niche; do not pad with outbound links expecting a quality boost.
  - Sufficient depth / body length — positive but diminishing; depth over padding.
  - Figures / screenshots — positive; use visuals where they clarify.
- Wording crafted to **complement, not contradict** the existing `{publisher_block}` / `{playbook_block}`.

## Out of scope
- Any numeric coefficient (β / R² / p / percentages) rendered anywhere — **quality-number red line**.
- Any visible "engagement / prediction" UI surface — that would force open thesis decision §8.1; deferred.
- Importing code or data from `qiita-ai-coding-analysis/` — findings are used as prose text only.
- Non-content factors (follower count, article age, posting time/weekday) — not article-controllable, excluded.
- `MAIN_SYSTEM_PROMPT` (the conversational dispatcher) — unchanged this slice.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** n/a — no UI change, no SSE envelope change.
- **Backend/API:** `prompts.py` gains a module constant + a `{engagement_block}` placeholder in two
  prompts; `content_agent.py` passes the constant in its two `.format()` call sites
  (`process_topic`, `generate_content_advice`). No route / SSE / provider / tool-gating change.
  **Quality-number red line: honored** — block is qualitative, zero numbers.
- **Data/DB:** n/a — no crawler / source / GCS change. The study report is referenced as text only.
- **Cross-cutting:** no new deps; in-vertical (AI-coding); no secrets; observability n/a; rollout via
  `deploy-backend.yml` (touches `backend/agents/**`); blast radius = prompt wording only, fully revertible.

## Acceptance criteria
1. Both content prompts include `{engagement_block}`, and `ENGAGEMENT_LEVERS_BLOCK` is defined in `prompts.py`.
2. The block carries the 5 content levers, in Japanese, with **no numeric values** and **no causal/guarantee phrasing**.
3. Both `content_agent.py` `.format()` call sites pass `engagement_block=` — no `KeyError` / missing-key at render.
4. No contradiction with the publisher / playbook blocks (code-block guidance framed as "purposeful, not filler").
5. No number or coefficient from the study leaks into any user-facing output.

## Delegated decisions
- **Results source** = Qiita `results.md` (recommendation taken; user-confirmed).
- **Application** = prompt-only editorial heuristics, no visible scoring surface (recommendation taken; user-confirmed).

## Open questions
(none — ready for approval)
