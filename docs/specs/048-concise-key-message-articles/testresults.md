# Test Results — Concise, key-message-first articles in the new-article flow

- **Spec:** 048-concise-key-message-articles
- **Run date:** 2026-10-20
- **Result:** all criteria pass (T10 with a pre-existing lint residual in `page.tsx`).

Per L-006 a row is PASS or FAIL only after its method ran. Rows not yet executed stay PENDING.
Live artifacts: session scratchpad `t8r1/`, `t8r2/`, `t8/` (rounds 1-3), not committed.

## Per criterion
| Criterion | Result | Who | Evidence |
|---|---|---|---|
| T1 schema round-trip | PASS | agent | `tests.test_concise_articles` check_schema_round_trip |
| T2 rendering | PASS | agent | check_renderers_include_key_message |
| T3 suggestions | PASS | agent | check_suggestions_key_messages_no_outline: 4 candidates -> 3, no outline in schema or merge, author value wins |
| T4 outline prompt | PASS | agent | check_outline_prompt_shape |
| T5 static fallback | PASS | agent | check_static_outline; plus the T6 baseline below shows `outline_from_brief` non-concise output byte-identical to HEAD |
| T6 wiring and isolation | PASS | agent | check_concise_rules_only_for_generate_new; baseline capture run against `git archive HEAD` and the working tree in the backend container (module paths printed: `/probe/base/backend/agents` vs `/app/agents`): chat-mode prompt, improve_existing prompt, both outputs and both static outlines have identical SHA-256 prefixes |
| T7 notice only for procedures | PASS | agent | check_notice_only_for_procedures: prose unchanged, ```text diagram unchanged, copied notice + heading stripped, inline notice stripped, bash block gets the notice, author method suppresses it |
| T8 live, conceptual topics | PASS (after cycle 2) | agent | Round 1 FAIL: visible 592/615/658/632/808/680 (808 > 800); t2_r2 used a ```text diagram that triggered the notice. Round 2 FAIL: 728/676/686/636/673/730 (2 over 700); the model itself wrote the notice into t1_r2 and t2_r1. Round 3: 625/640/620/605/672/613 — 6/6 at most 700; at most 3 point sections plus a closing section (t1_r1 4th = 2-sentence close, others まとめ/結び), no `###`; every opening states the subject and the key message; no fenced block, no notice; no first-person verification claims (grep for 確認しました/成功しました/動作しました/実行しました/試しました: none) |
| T9a live, procedural regression | PASS | agent | round 3 `proc`: bash block, 確認方法 section with この手順の確認方法は著者が未確認です。, 593 visible characters |
| T9 browser | PASS | agent | production after b60b63a (backend deployment Ready; frontend bundle contains the new label): 一番伝えたいこと absent in 既存の記事を改善, present under トピック in 新しく記事を作る; 2-3 chips after ブリーフ候補を作る (3 shown for topics 2 and 3); a typed value 「テスト：自分で書いた一文」 survived the suggestion response; the selected value reached the backend (the outline opens with 伝えたいこと built from it) and the confirmation card shows the 伝えたいこと row. The three study articles generated through this flow measured 574 / 646 / 648 visible characters, no code block, no notice |
| T10 no regression | PASS (lint residual) | agent | `test_guided_steps` 12/12 and `test_practice_info` 7/7 after the intentional updates below; frontend `npm run build` passes in `node:24-slim` with `tcw-auth042-node-modules` on a scratch copy; eslint passes on the three other changed files. `app/workspace/page.tsx` reports 2 `react-hooks/set-state-in-effect` errors at lines 94 and 118 — identical on the HEAD version, so pre-existing and outside this spec (residual risk, separate fix task) |
| T11 no numeric quality surface | PASS | agent | diff read: the only new number is the 500-700 character writing target; no score, prediction or coefficient |
| T12 gates | PASS (after fix) | agent | `/security-review`: no findings. `/code-review` (medium): 1 finding — `has_procedure_block` missed indented and `~~~` fences, so a procedural article could lose the notice. Fixed with a line parser that pairs open/close fences; T7 extended with indented-list, tilde and indented-with-copied-notice cases; all three test modules re-run and pass |

## Intentional test updates
- `test_practice_info.check_outline_prompt_no_fill_instruction`: the verification heading is now
  conditional (procedural briefs), so the assert checks the conditional wording.
- `test_practice_info.check_guard_reaches_only_generate_new`: generate_new now also passes
  `concise=True` and its static outline omits 確認方法 without a method; improve_existing passes
  `concise=False`.
- `test_guided_steps`: five fallback asserts compare against `outline_from_brief(brief, concise=True)`.

## Failures & follow-up
- T8 round 1 -> lowered the target to 500-600 characters, banned diagrams/templates in fences for
  conceptual topics, and keyed procedure detection on the fence info string
  (`has_procedure_block`). Lesson L-044.
- T8 round 2 -> sentence budget added to `CONCISE_ARTICLE_RULES`; the remaining unconditional
  notice sentence in `PRACTICE_INFO_RULES` made conditional; `strip_unverified_notice` removes a
  copied notice from articles without a procedure (L-039 enforcement in code). Lesson L-040 hit 2.
- Phase 7 code-review finding -> fence parser rewritten (indented, tilde, paired). Lesson L-044 hit 2.
