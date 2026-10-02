# Test results — Practice-information elicitation and no-fabrication guard

- **Spec:** 044-practice-info-no-fabrication
- **Status:** implemented 2026-10-02 — all backend criteria pass; T8, T9 and the browser part of T10 waived by the user (local sign-in unavailable)

Per L-006 a row is PASS or FAIL only after its method ran. Rows not yet executed stay PENDING.

| ID | Status | Owner | Evidence |
|---|---|---|---|
| T1 | PASS | agent | `docker compose run --rm -T backend python -m tests.test_practice_info`: `check_schema_round_trip` |
| T2 | PASS | agent | same run: `check_renderers_include_fields` |
| T3 | PASS | agent | same run: `check_suggestions_cannot_fill_practice_fields`; negative control (merge patched to copy model keys) went red |
| T4 | PASS | agent | same run: `check_outline_prompt_no_fill_instruction`; negative control (static heading removed) went red |
| T5 | PASS | agent | same run: `check_guard_reaches_only_generate_new` and `check_unverified_notice_placement`; negative control (guard flag ignored) went red |
| T6 | PASS (after cycle 1) | agent | round 1 FAIL: 0/3 articles had the notice. Round 2: 3/3 articles have a 確認方法 heading followed by この手順の確認方法は著者が未確認です。; no `\d+\.\d+` token in any article; the only 確認しました hit is inside a sample prompt the reader sends to Claude Code, not an author claim. The sections still give generic steps with `<...>` placeholders and no concrete commands or results |
| T7 | PASS (after cycle 1) | agent | round 1 FAIL: environment paraphrased to 「macOSの指定環境」. Round 2: macOS 15.4, Node.js 24.1 and Claude Code 2.1.7 appear verbatim; the verification section follows `npm test`; results state 3 failures before and 42 passes after, matching `actual_result`; no notice |
| T8 | PENDING (waived) | user | not executed. Local auth runs in Supabase mode and the Supabase project host no longer resolves (paused after production moved to Better Auth), so `/workspace` cannot be reached locally. The user chose to skip browser checks on 2026-10-02 |
| T9 | PENDING (waived) | user | not executed, same blocker. Covered only by `next build` type-checking and eslint; the follow-up block's runtime behavior is unverified. Run it once local Better Auth is set up |
| T10 | PARTIAL | agent | `tests.test_guided_steps` 12/12 pass; frontend `next build` in the image compiles and type-checks; eslint 9.39.4 on the two changed files exits 0. Browser chat-mode and improve-flow checks waived with T8 |
| T11 | PASS | agent | grep of all added backend/frontend lines for スコア, 点数, 予測, いいね, 係数, R2, p値, score, predict and `n/5`, `n/10` patterns returned no hits |
| T12 | PASS (after fixes) | agent | `/code-review` (medium) found three issues, all fixed and re-tested (see Gate findings). `/security-review` found no vulnerability. eslint on `page.tsx` reports two `react-hooks/set-state-in-effect` errors that exist identically in HEAD (lines 93/117 before, 94/118 after one added import) and are left as residual |

## Run log

**Live generation setup.** `scratchpad/live044/run.py` drove the real `MainAgent` inside the backend
container with the default provider: `stage=outline`, then `stage=draft` with the produced outline,
`web_search=false`. Fixed brief: Claude Code test-failure troubleshooting. Three runs with the five
practice fields empty, one with all five filled.

## Retrospect mapping (Phase 9, partial checkpoint)
- `phase 6 | 044 slice 2 | T6/T7` -> L-039 (required output enforced in code) and L-040 (new prompt
  rule conflicting with the evidence block's version ban). Queue cleared at this checkpoint; T8, T9
  and the browser part of T10 remain open independently (L-030).

## Gate findings (Phase 7, 2026-10-02)
1. `page.tsx` `runPropose` overwrote practice fields typed after the outline with the outline-time
   snapshot, so a method added after 未確認のまま進む was lost and the notice was wrongly inserted.
   Fix: the payload brief is merged with the current practice fields.
2. `page.tsx` `withSuggestedDefaults` restored a practice field the author had cleared from the stale
   suggestion copy. Fix: practice fields always come from the current brief.
3. A whitespace-only `verification_method` counted as present on the backend but missing on the
   frontend, so neither the method nor the notice appeared. Fix: `normalize_brief` strips practice
   fields to `None` when blank, and the guard checks the stripped value. New unit check
   `check_blank_practice_values_count_as_missing` (7/7 pass); its negative control went red.

Fixes 1 and 2 are verified by `next build` type-checking and code reading only; their runtime
behavior needs the waived browser checks (T9) once local Better Auth exists.

## Retrospect mapping (Phase 9)
- `phase 7 | 044 slice 3 | code-review` -> L-041 (an invariant must hold on every copy/merge path).

