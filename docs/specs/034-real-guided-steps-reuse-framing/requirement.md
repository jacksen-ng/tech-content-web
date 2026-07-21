# Requirement — Real guided-writing middle steps + reuse-oriented framing

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 034-real-guided-steps-reuse-framing

## Problem / why now
The guided-writing workflow shows Japanese loading states such as `AI が内容を分析中…` and
`AI が構成案を作成中…`, but three middle steps of that flow are not driven by the model at all.
`analysis_for_existing_content` (workflow.py) only checks for the substrings `##`, ` ``` `, and
`http` and then assembles fixed prose — any pasted article yields nearly the same "analysis".
`outline_from_brief` returns one hardcoded 8-section skeleton regardless of `content_type`.
`support_suggestions` returns five fixed tips unrelated to the brief. This is the same failure
family as L-011 (a progress/analysis UI asserting more than its runtime data backs): the UI
claims the AI is analyzing when no model ran. Separately, three prompt strings still frame
articles around popularity (`人気が出そうなタイトル案`, `人気記事の傾向に合わせた…`,
`【関連する人気記事の構造分析】`), which contradicts the thesis position that likes are an
observational response variable, not a quality target (roadmap Phase 2 / Phase 5).

## In scope
- Replace the three static middle-step helpers with real LLM calls (existing-content analysis,
  new-content outline, new-content writing suggestions), each keeping its current static function
  as a graceful fallback when the provider errors (non-quota).
- The LLM prompts审视 the draft/brief from **reusable-practice dimensions** (runtime environment,
  tool/model version, verification date, expected-vs-actual result, limitations) — introduced at
  the prompt layer only, per the delegated decision.
- Sweep all three popularity-framed prompt strings to reader-problem / reusability wording
  (prompts.py:224, prompts.py:237, article_structure.py:77).

## Out of scope
- No new `article_brief` fields and no `BRIEF_SUGGESTION_SCHEMA` changes — the reusable-practice
  dimensions enter as prompt *viewpoint*, not as new form fields (that is roadmap Phase 2 proper,
  which needs frontend + schema work and its own spec).
- No frontend changes: loading copy, the token stream contract, and SSE events are unchanged.
- No pre-publication review step (roadmap Phase 3) and no evaluation (Phase 4).
- No change to the final `generate_article` call itself beyond the popularity-wording sweep.
- No visible engagement/quality score surface (CLAUDE.md §8.1 stays closed).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** n/a — no component, state, or copy change; the existing loading states now
  become truthful because a real model runs behind them.
- **Backend/API:** `backend/agents/main_agent.py` — `_stream_workflow` improve_existing and
  generate_new branches call new `_suggest_*` provider methods instead of the static helpers;
  new methods mirror the existing `_suggest_workflow_brief` pattern (generate_json / try-fallback /
  re-raise on quota). `backend/agents/workflow.py` — add pure prompt-builder + parse helpers;
  keep `analysis_for_existing_content` / `outline_from_brief` / `support_suggestions` as
  fallbacks. `backend/agents/prompts.py` + `backend/agents/article_structure.py` — wording sweep.
  No change to the 5-agent loop shape, tool gating, or the grounding gate. **Quality-number red
  line:** new LLM outputs must stay qualitative — no scores, no likes prediction, no coefficients
  (same guardrail string already in `BRIEF_SUGGESTION_SYSTEM`).
- **Data/DB:** n/a — no crawler, corpus, GCS, or persistence change.
- **Cross-cutting:** no new dependency. Latency: each affected middle step gains one LLM
  round-trip (~2–4s); accepted per delegated decision, bounded by the static fallback. Blast
  radius limited to the guided-writing chat path; corpus grounding and article generation
  unchanged. Entity/vendor attribution in new outputs still governed by tool-facts (L-004).

## Acceptance criteria
1. Pasting two clearly different existing articles into the improve flow yields two clearly
   different analyses that reference the actual pasted content (not the fixed 3-branch prose).
2. Two briefs of different `content_type` (e.g. troubleshooting vs tutorial) yield structurally
   different outlines, and each outline reflects at least one reusable-practice dimension when the
   brief lacks it (e.g. flags missing verification date / environment / limitations).
3. When the provider raises a non-quota error, each step falls back to its existing static helper
   and the flow still completes (no exception surfaces to the user).
4. When the provider raises a **quota** error in one of the two new middle steps, the step also
   falls back to its static helper and the flow completes (option B — middle steps never hard-fail
   on quota; this diverges from `_suggest_workflow_brief`, which re-raises).
5. `grep -rn "人気\|バズ\|viral" backend/agents` returns only the guardrail line in workflow.py:63
   (the禁令), i.e. all three popularity-framed strings are gone.
6. No new LLM output renders a numeric quality/engagement score (manual read of the new prompts +
   one live run).

## Delegated decisions
- **Analysis viewpoint:** align to reusable-practice dimensions (environment, tool/model version,
  verification date, expected-vs-actual, limitations) at the prompt layer — recommendation taken.
- **Latency vs truthfulness + quota handling (option B):** change all three steps; on **any**
  provider error including quota, fall back to the static template so a demo under quota pressure
  never hard-fails a middle step. This intentionally diverges from `_suggest_workflow_brief`
  (re-raise on quota) and is scoped to the two NEW middle-step methods only — the existing
  brief-suggest method is left unchanged (still re-raises on quota; flagged as a residual
  hard-fail point if full quota resilience is later wanted).
- **Call granularity (self-decided, low-stakes):** generate_new emits its writing-suggestions and
  outline from a **single** `generate_json` call (one round-trip, more coherent), parsed into the
  existing two-part rendered text.

## Open questions
(none)
