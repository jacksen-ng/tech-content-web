# Requirement — brief-assist UI

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 004-brief-assist-ui

## Problem / why now
The current generate-new workflow treats the first textarea and the `トピック` field as two separate
manual inputs, which creates duplication. It also assumes the user can already articulate purpose,
problem, solution, and reader outcome before writing. For AI-coding / vibe-coding writing, many users
start with either a clear article idea or scattered fragments from a coding session. The intake UI
should support both states: direct entry when the user knows what they want, and GPT-assisted brief
generation when the user only has fragments.

## In scope
- Split the generate-new intake into two input modes:
  - **Idea mode:** user has a clear idea or title and can write it directly.
  - **Fragments mode:** user has rough notes, errors, tools, commands, logs, or scattered thoughts and
    can ask GPT to suggest the article brief.
- Remove the visual duplication between the top `テーマ / メモ` textarea and the separate `トピック`
  free-input field.
- Replace the `トピック` free input with selectable topic candidates plus a custom write option.
- Add selectable options for:
  - `想定読者`
  - `使ったツール`
  - existing article type / code policy / diagram policy controls
- Let GPT suggest candidates for:
  - topic
  - purpose
  - problem
  - solution
  - reader outcome
- Hide `読後にできること` from the UI for now, while keeping `ArticleBrief.reader_outcome` in the
  request contract and allowing the backend to infer it from the brief.
- Keep every generated suggestion optional: user can apply it, ignore it, or write their own value.
- Preserve confirmation before full article generation.
- Keep user-facing UI copy Japanese and keep scope within AI coding / vibe coding / harness engineering.

## Out of scope
- A new database, saved suggestion history, accounts, publishing, or cross-device draft persistence.
- A visible engagement score, predicted likes, quality score, coefficients, p-values, R², or any
  study-number UI.
- New crawler sources or importing code/data from `qiita-ai-coding-analysis/`.
- A generic writing assistant for domains outside AI coding / vibe coding / harness engineering.
- Adding new frontend or backend package dependencies.
- A separate non-streaming brief endpoint unless the recommended SSE approach is rejected.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** Replace the generate-new left-panel intake with a staged brief assistant. The top
  area becomes a mode-aware input: clear idea vs rough fragments. The old `トピック` field becomes
  a candidate picker with custom entry, not a duplicate textarea. `想定読者` and `使ったツール` become
  chip / multiselect style controls with custom input. `目的`, `問題`, and `解決` gain GPT suggestion
  actions plus manual edit. `読後にできること` is removed from visible UI but remains in state and
  payload after backend inference. The proposal card should continue to show the useful brief summary,
  including inferred reader outcome if present.
- **Backend/API:** Keep `POST /chat/stream` as the single SSE endpoint. Extend the guided workflow with
  a `brief_suggest` stage or compatible existing `brief` stage behavior that returns structured
  `article_brief` suggestions through an existing `propose` event or an additive SSE event. The backend
  should infer missing `reader_outcome` from topic / purpose / problem / solution before outline and
  draft generation. No quality numbers are emitted.
- **Data/DB:** n/a. No persistence change; browser local draft storage remains unchanged.
- **Cross-cutting:** No new dependencies. Pasted fragments and existing content remain a trust boundary:
  do not log full user notes, pasted articles, or generated drafts. Verification runs in Docker per
  L-001/L-002/L-003.

## Acceptance criteria
1. Generate-new intake clearly supports two starts: clear idea and rough fragments.
2. The top textarea and `トピック` no longer duplicate the same responsibility.
3. Topic can be selected from GPT/static candidates or written manually.
4. `想定読者` is selectable from common options and still allows custom text.
5. `使ったツール` supports selectable tools and custom entries.
6. `目的`, `問題`, and `解決` can be filled manually or from GPT-generated suggestions.
7. `読後にできること` is not shown in the UI, but `ArticleBrief.reader_outcome` remains in the data
   contract and can be inferred before outline/draft generation.
8. All GPT-generated suggestions are optional and user-controlled: apply, ignore, or overwrite.
9. Full article generation still requires explicit confirmation.
10. No UI or assistant response surfaces predicted likes, engagement scores, coefficients, p-values,
    R², or other study numbers.
11. Frontend and backend builds pass in Docker; lint does not gain new issues beyond documented
    pre-existing debt.

## Delegated decisions
- Use the user's requested product behavior as direction: support both users with clear ideas and users
  with rough fragments.
- Recommended implementation: reuse the existing `/chat/stream` SSE route for brief suggestions instead
  of adding a new endpoint.
- User approved Option A on 2026-07-01: reuse `/chat/stream` with a `brief_suggest` stage.

## Open questions
(none)
