# Implementation — Practice-information elicitation and no-fabrication guard

- **Status:** implemented (2026-10-02; browser checks T8-T9 waived)
- **Spec:** 044-practice-info-no-fabrication
- **Branch:** none proposed; recent specs landed on `main`. Every Git action waits for the user's
  explicit approval.
- **Domain skills:** tcw-backend (slices 1-2), tcw-frontend (slice 3).

## Slice 1 — Brief fields end to end
- `backend/api/schemas/chat.py` `ArticleBrief`: add `prerequisites`, `environment`,
  `verification_method`, `actual_result`, `limitations`, each `str | None`, `max_length=1000`.
- `backend/agents/workflow.py`: add the five keys to `_FIELD_LABELS` (前提知識, 実行環境・バージョン,
  確認方法, 実際の結果, 適用できない条件) and to the `brief_context` key list.
- `backend/agents/content_agent.py` `_brief_block`: render the five keys with the same labels.
- `frontend/lib/types.ts` `ArticleBrief`: add the five optional fields.
- `BRIEF_SUGGESTION_SCHEMA` and the merge key list in `parse_brief_suggestions` stay unchanged, so the
  model cannot fill the new fields; author values pass through because the merge starts from the
  current brief.

## Slice 2 — No-fabrication guard
- `backend/agents/workflow.py` `outline_support_prompt`: replace the line that tells the model to add
  practice-information headings when the brief lacks them (currently :386) with requirements to
  (a) always include a 確認方法 heading, (b) include environment, result and limitation headings only
  for information present in the brief, and (c) never invent versions, dates or results.
- `outline_from_brief` (static fallback): add `## 確認方法` before `## 読後にできること`.
- `backend/agents/content_agent.py`: add a Japanese rule block `PRACTICE_INFO_RULES` (in
  `agents/prompts.py`) and inject it into the generation user prompt only when the caller requests it.
  Rules:
  - 実行環境・バージョン、実行結果、検証内容、数値は、記事ブリーフと取得済みの根拠に書かれたものだけを使い、創作しない。
  - 必ず「確認方法」の節を設ける。ブリーフに確認方法があればそれに基づいて書く。無い場合は、その節に「この手順の確認方法は著者が未確認です。」と書き、確認手順や結果を作らない。
  - ブリーフに実際の結果が無い場合、著者が確認したかのような記述（「成功しました」など）をしない。
  - この規則は、文体や記事の型の指示より優先する。
- `generate_article` gains a keyword `practice_guard: bool = False`; `MainAgent` passes `True` from the
  `generate_new` workflow generation path (including regeneration with revision feedback). Chat mode
  and `improve_existing` keep `False`.

## Slice 3 — Frontend form and follow-up
- `frontend/components/workflow/WorkflowPanel.tsx`: the 実践情報 group and five fields per design.md,
  non-compact form only, no suggestion chips.
- `frontend/app/workspace/page.tsx` `handleGenerateOutline`: when `environment` or
  `verification_method` is empty and the follow-up is not acknowledged, show the follow-up block
  instead of sending. 入力する closes it and focuses the first empty field; 未確認のまま進む sets the
  acknowledgment and sends. Reset the acknowledgment on workflow switch and new article. Disable
  構成案を作成 while the block is visible.

## Tier-2 actions this spec authorizes
Edits to the files listed above, new unit tests under `backend/tests/`, container-based test, lint
and build runs, local `docker compose` runs, and live `generate_new` generations against the local
backend for verification (a few LLM calls).

## Tier-1 pauses
- Any Git action (commit, push) waits for explicit approval.
- Any delete waits for per-action approval.
- A change to the copy or layout in design.md returns to the user.

## Deviation log
- **2026-10-02, slice 2 — static outline heading scoped.** `outline_from_brief` also serves the
  `improve_existing` generation path, so it gained `with_verification` (default `True`) and
  `_generate_workflow_article` passes `workflow == "generate_new"`; the improve flow's static outline
  is unchanged, as requirement.md's scope requires.
- **2026-10-02, slice 2 — guard strengthened after T6/T7 failed (cycle 1 of 3).** Prompt-only rules
  were not enough: 0/3 empty-brief articles carried the notice, and the evidence block's
  version-number ban (`prompts.py` EVIDENCE_EMPTY_FACTS / EVIDENCE_BLOCK_TEMPLATE) suppressed the
  author's own environment. `PRACTICE_INFO_RULES` now also goes into the system prompt and states that
  brief values are first-hand and exempt from that ban; `ensure_unverified_notice` in
  `content_agent.py` guarantees the notice in code when no verification method was given. Intent
  unchanged.
- **2026-10-02, slice 3 — follow-up state location.** The follow-up state lives in `GeneratePanel`
  (WorkflowPanel.tsx) rather than `page.tsx`. The panel unmounts on workflow switch, which resets the
  acknowledgment; the app has no separate new-article action. The live button label is 構成案を作る,
  not 構成案を作成 as design.md wrote.
