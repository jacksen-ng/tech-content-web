# Testing — Concise, key-message-first articles in the new-article flow

- **Status:** implemented (2026-10-20, b60b63a)
- **Spec:** 048-concise-key-message-articles

Phase 6 runs this file top to bottom. Runtime checks run in containers, never on the host. Per L-006
a row is PASS or FAIL only after its method ran; per L-016 each method names the wrong
implementation it must catch.

**Visible characters** = the article Markdown with all whitespace removed and Markdown markers
removed (`#`, `*`, `` ` ``, `>`, `|`, and leading list markers `-` / `N.`). The same function is
used for every live row.

## Slice 1 — `key_message` brief field and suggestions
- [ ] **T1 — schema round-trip.** Unit test: `ArticleBrief.model_validate` keeps `key_message`; a
  payload without it validates with `None`. Catches: the field silently dropped by Pydantic.
- [ ] **T2 — rendering.** Unit test: `brief_context` and `_brief_block` include 一番伝えたいこと and the
  value when set, omit it when empty. Catches: a field accepted but never shown to the model.
- [ ] **T3 — suggestions.** Unit test: `parse_brief_suggestions` on a JSON string with
  `key_messages` (4 items), `article_brief.key_message` and `article_brief.outline` returns
  `key_messages`, merges `key_message` only when the current brief has none, and the merged brief has
  no `outline`. `BRIEF_SUGGESTION_SCHEMA` has no `outline` key under `article_brief`. Catches: the
  suggestion step still pre-filling the outline (the topic 1 bug).

## Slice 2 — Outline built around the key message
- [ ] **T4 — outline prompt.** Unit test: `outline_support_prompt` with a key message contains it,
  「3つまで」, 「今回は扱わないこと」; it does not contain the old 「チュートリアルなら」 template or an
  unconditional 「必ず「確認方法」の見出し」. Catches: the old long template surviving.
- [ ] **T5 — static fallback.** Unit test: `outline_from_brief(brief, concise=True)` has at most 3
  `##` headings and no 確認方法 when the brief has no verification method; with a verification method
  it has 確認方法; `concise=False` output equals the pre-change output for the same brief. Catches: a
  fallback that reintroduces the long shape, or a change leaking into the improve flow.

## Slice 3 — Concise generation mode
- [ ] **T6 — wiring and isolation.** Unit test with a capturing fake provider: a `generate_new`
  workflow generation sends `CONCISE_ARTICLE_RULES` in both system and user prompts and does not send
  「記事が長いほど」; chat-mode and `improve_existing` generations send prompts byte-identical to a
  baseline captured from the pre-change code for the same inputs. Catches: rules never reaching the
  model, or leaking into out-of-scope flows.
- [ ] **T7 — notice only for procedures.** Unit test: with no verification method, an article text
  without a fenced code block is returned unchanged; one with a code block gets the notice. Catches:
  the notice still forced into conceptual articles, or lost from procedural ones.
- [ ] **T8 — live, conceptual topics.** In the backend container, run the real workflow path
  (brief suggestion → outline → draft, provider GPT-6 Luna) for the three study topics, two runs
  each, idea text = the title, `key_message` = the first suggested candidate, other fields left to
  defaults, practice fields empty. Record each article. PASS only if: at least 5 of 6 are at most 700
  visible characters and none exceeds 800; each has at most 3 `##` sections besides a closing
  section and no `###`; the first paragraph states what the article covers; the key message is
  conveyed in the opening (manual read); no fenced code block; no 確認方法 notice; no first-person
  verification or invented results (manual read). Catches: prompt rules overridden by older blocks
  (L-040) or ignored by the model (L-039).
- [ ] **T9a — live, procedural regression.** One run with a procedural brief (code strategy
  実行できるサンプル, verification method empty): the article has a 確認方法 section with
  この手順の確認方法は著者が未確認です。 Catches: the spec 044 guard broken by the code-block condition.

## Slice 4 — Frontend field and card row
- [ ] **T9 — browser (production, after the approved push).** On `/workspace`: 一番伝えたいこと
  appears under トピック only in 新しく記事を作る; after ブリーフ候補を作る it shows up to 3 chips; a
  typed value is not overwritten by suggestions; the outline request body carries it (network); the
  confirmation card shows 伝えたいこと. Catches: a field that renders but never reaches the backend, or
  is overwritten by defaults (L-041).
- [ ] **T10 — no regression.** `python -m tests.test_guided_steps` and `python -m
  tests.test_practice_info` pass in the backend container (updated where spec 048 intentionally
  changes behavior, each change listed in testresults); frontend `npm run lint` and `npm run build`
  pass in the container.

## Cross-cutting
- [ ] **T11 — no numeric quality surface.** Manual read of the diff: no score, prediction or
  coefficient text added (CLAUDE.md §6, §8.1). The 700-character figure is a writing target, not a
  quality claim.
- [ ] **T12 — gates.** `/code-review` and `/security-review` run on the diff, or are recorded as
  unavailable with focused checks run instead.
