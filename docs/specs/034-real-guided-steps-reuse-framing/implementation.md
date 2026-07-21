# Implementation — Real guided-writing middle steps + reuse-oriented framing

- **Proposed branch:** feat/real-guided-steps-reuse-framing (creating it is a git action, approved per-action at Phase 8)

Note: current working branch is `feat/workspace-timeline-and-model-picker`. Confirm at Phase 8
whether to branch fresh from main or stack on the current branch.

## Slices

### Slice 1 — Reuse-oriented wording sweep (smallest shippable, zero-LLM)
- Surface: `backend/agents/prompts.py` (lines 224, 237), `backend/agents/article_structure.py` (line 77)
- Skill: tcw-backend
- Changes:
  - prompts.py:224 `人気が出そうなタイトル案を 3 つ` → reader-problem / clarity wording
    (e.g. `読者の課題に響くタイトル案を 3 つ`).
  - prompts.py:237 `出版元の人気記事の傾向に合わせた魅力的なタイトル` → reusability wording
    (e.g. `読者が課題を解決・再現できることが伝わるタイトル`).
  - article_structure.py:77 `【関連する人気記事の構造分析】` → `【関連記事の構造分析】`.
- Rationale: independent, safe, directly aligns with the thesis position; ship first.

### Slice 2 — Real existing-content analysis (improve_existing)
- Surface: `backend/agents/workflow.py` (new prompt-builder + parse helper; keep
  `analysis_for_existing_content` as fallback), `backend/agents/main_agent.py` (new
  `_suggest_content_analysis`, wired into the improve_existing branch at ~line 369)
- Skill: tcw-backend
- Design:
  - workflow.py: add `content_analysis_prompt(existing_content, brief)` (pure string builder) and
    a reusable-practice viewpoint system constant `CONTENT_ANALYSIS_SYSTEM` (reuses the same
    no-numbers guardrail sentence as `BRIEF_SUGGESTION_SYSTEM`). Prompt asks the model to read the
    pasted article and name, in qualitative Japanese, what a reader would need to reuse it that is
    currently missing/weak across: runtime environment, tool/model version, verification date,
    expected-vs-actual result, reproducible steps, limitations. Output is plain prose (no schema
    needed for a free-text analysis) — use `provider.generate`.
  - main_agent.py `_suggest_content_analysis(provider, existing_content, brief)`: try
    `provider.generate`; on **any** exception (including quota, option B) `log.warning` + return
    `analysis_for_existing_content(...)` (existing static). Diverges from `_suggest_workflow_brief`
    intentionally — middle steps do not re-raise on quota.
  - Replace `final_text = analysis_for_existing_content(...)` in the improve_existing branch with
    the new method call. Keep the trailing `\n\nこの方針で改善版を生成できます。…` line and the
    `proposal_payload(...)` append unchanged.

### Slice 3 — Real outline + writing suggestions (generate_new), one LLM call
- Surface: `backend/agents/workflow.py` (new prompt-builder + parse for a combined
  suggestions+outline JSON; keep `outline_from_brief` / `support_suggestions` as fallbacks),
  `backend/agents/main_agent.py` (new `_suggest_outline_and_support`, wired into the generate_new
  branch at ~line 373)
- Skill: tcw-backend
- Design:
  - workflow.py: add `outline_support_prompt(brief)` + `OUTLINE_SUPPORT_SYSTEM` (reuse-practice
    viewpoint, no-numbers guardrail) and `OUTLINE_SUPPORT_SCHEMA`
    (`{"suggestions": str, "outline": str}` — outline as a markdown-heading block string,
    suggestions as prose). Add `parse_outline_support(raw, brief)` returning `(suggestions, outline)`
    with fallback to `support_suggestions(brief)` / `outline_from_brief(brief)` on missing keys.
  - main_agent.py `_suggest_outline_and_support(provider, brief)`: try `provider.generate_json`;
    on **any** exception (including quota, option B) → warn + return the two static outputs
    (`support_suggestions(brief)`, `outline_from_brief(brief)`).
  - In the generate_new branch, replace the `outline = brief.get("outline") or outline_from_brief(brief)`
    + `final_text = support_suggestions(brief)` pair with the single method call; keep the
    `brief["outline"] = outline`, the `\n\n構成案:\n` composition, the trailing
    `この内容で Markdown 記事を生成できます。` line, and `proposal_payload(..., outline=outline)`.
  - Leave `_generate_workflow_article`'s own `brief.get("outline") or outline_from_brief(brief)`
    (line ~508) intact — it is the draft-stage fallback when a brief arrives without an outline.

## Authorized Tier-2 actions
- Edit the four backend files above; add new pure helpers + prompt constants to workflow.py and
  new `_suggest_*` methods to main_agent.py.
- Add/adjust backend tests under `backend/tests/` for the wording sweep and the fallback paths.
- Update `docs/research-informed-improvement-roadmap.md` current-state row and the tcw-backend
  skill snapshot if the middle-step behavior description drifts.
- No git actions, no deletes, no dependency changes.

## Deviation log
Phase 7 (`/code-review` high) surfaced 7 findings; fixes applied, all keep the approved intent
(real, truthful, red-line-safe middle steps). Phase 6 re-run green (12 unit checks).
- **[2] CONFIRMED** — `except Exception` in both `_suggest_*` swallowed `ProviderSwitch` (a control
  signal, not an error): in auto mode a primary-quota switch degraded to static instead of using
  the healthy fallback, and suppressed the `provider_switch` banner for the rest of the request.
  Fix: re-raise `ProviderSwitch` in both methods; the two `_stream_workflow` call sites catch it,
  yield `provider_switch`, and retry on the now-switched provider (mirrors main loop line 231).
- **[1] CONFIRMED** — content_analysis truncated the draft at 8000 chars, making the reviewer flag
  already-present later sections as missing. Fix: raise to 12000 (matches `_source_content_block`)
  + an explicit note telling the model not to claim omitted tail sections are absent.
- **[3] PLAUSIBLE (red line)** — LLM analysis reached the critique surface with only a prompt-level
  number ban. Fix: added code-level `contains_forbidden_score` guard (matches only explicit
  score/prediction shapes — 再現性スコア: N, N/5, いいね数 N, 予測/想定いいね — never versions,
  dates, or plain counts); on a hit the step falls back to the number-free static helper.
- **[4] PLAUSIBLE** — LLM outline could be prose with no headings. Fix: `parse_outline_support`
  falls back to `outline_from_brief` when the outline carries no `#`.
- **[6] CONFIRMED (cleanup)** — extracted `_static_outline_support(brief)` (was duplicated 4×).
- **[7] test gap** — added tests for the real ProviderSwitch path, the forbidden-score guard, and
  the non-heading fallback (12 checks total).
- **[5] NOT a defect** — frontend already shows action-level loading (`LOADING_ANALYZE` /
  `LOADING_OUTLINE` in `workspace/page.tsx`) during the blocking call; no backend phase event
  needed. No change.
