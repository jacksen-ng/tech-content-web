# Requirement — workflow-guided writing

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 003-workflow-guided-writing

## Problem / why now
The current workspace starts from a free-form chat prompt and lets the backend infer `explore`,
`optimize`, or `draft` from message shape. That makes the product feel like a general chat wrapper:
there is no reliable workflow for writers who already have content, and no structured intake for
writers starting from a topic or rough notes. The next product step is to make the app visibly about
AI-coding / vibe-coding content creation: choose a writing workflow, collect the minimum useful
article brief, use qualitative engagement heuristics from the Qiita study, and move deliberately
from analysis or outline to Markdown editing.

## In scope
- Two first-class workflows:
  - **Improve existing content:** paste existing technical content, analyze it, ask for missing
    reader / purpose / outcome context, provide improvement advice, generate a revised Markdown
    draft, compare original vs revised, then apply / regenerate / edit manually.
  - **Generate new content:** start from a topic, idea, or rough notes; collect a guided article
    brief; propose an outline; provide support suggestions; ask for confirmation; generate a full
    Markdown article.
- A shared `ArticleBrief` contract for both workflows:
  - content type
  - target readers
  - purpose
  - reader outcome
  - tools used
  - problem
  - solution
  - code strategy
  - visual / diagram plan
  - outline
- Backend workflow control based on explicit `workflow`, `stage`, and `article_brief` fields rather
  than only `_detect_conversation_mode`.
- A safe loop policy:
  - collect only the minimum required fields before outline / rewrite;
  - ask one missing question per turn;
  - allow skip / default;
  - require user feedback for regeneration;
  - avoid endless checklist questioning.
- Frontend workflow selector plus guided UI for the two cases, using the existing two-column
  workspace and shared Markdown editor.
- Local-only draft saving for v1, ready to be replaced by persisted publishing/history later.

## Out of scope
- Real publishing, accounts, cross-device draft history, or database-backed document storage.
- A visible engagement score, predicted likes, quality score, or performance-prediction UI.
- New crawler sources or importing data/code from `qiita-ai-coding-analysis/`.
- A general-purpose writing assistant outside AI coding / vibe coding / harness engineering.
- A multi-page marketing landing site. The first screen is a workflow selector for the product,
  not a promotional page.
- New runtime dependencies unless separately approved through the dependency provenance gate.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** Touches the workspace entry, intent column, proposal card, output editor, and
  client state. The first screen becomes a compact workflow selector with the app name, short
  description, and two actions. After workflow selection, the left column renders guided intake
  rather than only free-form chat. The right column remains the canonical Markdown editor and gains
  copy / local-save / regenerate affordances. Existing onboarding stays separate: `UserProfile`
  controls assistant tone, while `ArticleBrief.target_readers` controls article audience.
- **Backend/API:** Keep `POST /chat/stream` as the single streaming endpoint, but extend the request
  with `workflow`, `stage`, `existing_content`, `article_brief`, and `revision_feedback`. Add workflow
  routing inside `MainAgent` or a small workflow helper while preserving provider abstraction and the
  existing `ContentAgent`. Extend proposal payloads to carry the full brief. Add qualitative analysis
  / outline / compare outputs without changing the route into non-streaming RPCs. The quality-number
  red line holds: no numeric quality claims or engagement predictions are emitted.
- **Data/DB:** No relational DB, no GCS schema change, no crawler/source change. Draft save is local
  browser storage only. Server-side session state remains in-memory and short-lived.
- **Cross-cutting:** No new dependencies planned. Scope stays inside AI coding / vibe coding / harness
  engineering. User-pasted content is a trust boundary: do not log full pasted articles or generated
  drafts. Rollout touches frontend and backend Cloud Run targets. Blast radius is the primary writing
  path; Library and Style Guide should remain unaffected.

## Acceptance criteria
1. The first workspace screen offers exactly two workflow entry actions: improve existing content and
   generate new content, with Japanese user-facing copy.
2. Both workflows collect and maintain a shared `ArticleBrief`, and the UI distinguishes article
   target readers from the user's onboarding profile.
3. The backend accepts explicit workflow/stage/brief context and no longer relies solely on
   free-form mode inference for the guided paths.
4. The generate-new loop asks at most one missing brief question per assistant turn, allows skip or
   default, and proceeds once the minimum brief is complete.
5. The improve-existing loop analyzes the pasted content before rewrite, asks for missing reader /
   purpose / outcome context when needed, and requires confirmation before applying a rewrite.
6. Proposal / confirmation cards summarize the full useful brief, not only topic / audience / angle /
   outline.
7. The editor supports preview, copy Markdown, local save, manual editing, and regenerate with
   explicit user feedback.
8. No UI or assistant response surfaces predicted likes, engagement scores, coefficients, p-values,
   R², or other study numbers.
9. Container-based frontend build and backend smoke checks pass; lint must not gain new errors beyond
   any pre-existing documented debt.

## Delegated decisions
- Use the user's two-case concept as the product direction: improve existing content and generate new
  content.
- Preserve a single `/chat/stream` SSE endpoint and add workflow context instead of creating multiple
  workflow-specific endpoints.
- Use the first screen as a workflow selector, not a marketing landing page.
- Use local browser storage for v1 draft saving.
- Apply Qiita results only as qualitative review rules; do not build an engagement score.
- Keep regeneration feedback-driven; do not provide a blind "random retry" loop.

## Open questions
(none blocking for the draft spec; user approval of this doc set is required before implementation)
