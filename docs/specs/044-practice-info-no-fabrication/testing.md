# Testing — Practice-information elicitation and no-fabrication guard

- **Status:** implemented (2026-10-02; browser checks T8-T9 waived)
- **Spec:** 044-practice-info-no-fabrication

Phase 6 runs this file top to bottom. Runtime checks run in containers (`docker compose`), never on
the host. Per L-006 a row is PASS or FAIL only after its method ran; per L-016 each method names the
wrong implementation it must catch.

## Slice 1 — Brief fields end to end
- [ ] **T1 — schema round-trip.** Unit test: `ArticleBrief.model_validate` with the five fields
  keeps all five in `model_dump()`; a payload without them validates with all five `None`.
  Catches: fields missing from the schema, which Pydantic would silently drop.
- [ ] **T2 — rendering.** Unit test: `brief_context` and `_brief_block` output each contain the five
  Japanese labels and values when set, and omit them when empty. Catches: fields accepted but never
  shown to the model.
- [ ] **T3 — suggestions cannot fill the new fields.** Unit test: feed `parse_brief_suggestions` a
  JSON string whose `article_brief` includes `environment` and `verification_method` values, with an
  empty current brief; assert the merged brief has neither. A second case with author values set
  asserts they survive unchanged. Catches: a merge that copies arbitrary model keys or drops author
  input.

## Slice 2 — No-fabrication guard
- [ ] **T4 — outline prompt.** Unit test: `outline_support_prompt` for an empty-practice brief does
  not contain ブリーフに無ければ見出しとして補う and does contain 確認方法 and an instruction not to invent
  versions or results. `outline_from_brief` output contains `## 確認方法`. Catches: the old fill
  instruction surviving.
- [ ] **T5 — guard wiring.** Unit test with a capturing fake provider: a `generate_new` workflow
  generation sends a user prompt containing the `PRACTICE_INFO_RULES` text; a chat-mode or
  `improve_existing` generation does not. Catches: the rule never reaching the model, or leaking into
  out-of-scope flows.
- [ ] **T6 — live, empty practice info.** Against the local backend, run three `generate_new`
  generations from one fixed brief (topic, readers, tools, problem, solution set; five practice
  fields empty). For each article assert: a 確認方法 heading exists; it contains 著者が未確認; no
  version-like token (regex `\d+\.\d+`) appears that is absent from the brief and the evidence; no
  sentence claims the author ran or confirmed something (manual read for 成功しました / 確認しました /
  動作しました in first person). Record the three articles. Catches: the model inventing versions or
  results despite the rule. FAIL if any of the three violates.
- [ ] **T7 — live, filled practice info.** Same brief with all five fields filled with distinctive
  values. Assert the environment string and the verification method appear in the article, the
  verification section does not say 未確認, and no stated result contradicts `actual_result` (manual
  read). Catches: a guard so strict that it suppresses author-supplied information.

## Slice 3 — Frontend form and follow-up
- [ ] **T8 — form.** Browser check on local `/workspace`: the 実践情報 group shows five fields with the
  design.md labels, no suggestion chips, and typed values reach the request body (network panel).
- [ ] **T9 — follow-up paths.** Browser check: with 確認方法 empty, click 構成案を作成; the block
  appears and no `/chat/stream` request is sent. 入力する closes it, sends nothing, focuses the empty
  field. Click again, choose 未確認のまま進む; exactly one request is sent. A third click sends without
  the block. With both fields filled from a fresh article, the block never appears. While the block
  is visible, 構成案を作成 is disabled. Catches: a block that still lets the request through, or that
  never appears (L-012).
- [ ] **T10 — no regression.** Run the existing `python -m tests.test_guided_steps` in the backend
  container; drive one chat-mode message and one improve-flow analysis in the browser and confirm both
  complete. Run the frontend lint and build in the container.

## Cross-cutting
- [ ] **T11 — no numeric quality surface.** Manual read of the diff: no new score, prediction or
  coefficient text in prompts or UI (CLAUDE.md §6, §8.1).
- [ ] **T12 — gates.** `/code-review` and `/security-review` run on the diff, or are recorded as
  unavailable with the focused checks run instead.
