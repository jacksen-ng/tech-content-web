# Implementation — workflow-guided writing

- **Proposed branch:** `codex/workflow-guided-writing` (creating or switching branches is a git action and requires explicit per-action approval)

## Slices
1. **Shared workflow contracts** → `backend/api/schemas/chat.py`, `frontend/lib/types.ts` → **tcw-backend + tcw-frontend**
   - Add `WorkflowKind`, `WorkflowStage`, `ArticleBrief`, optional `existing_content`, optional
     `revision_feedback`, and expanded proposal payload fields.
   - Keep existing fields backward-compatible where possible so current chat requests still parse.
   - Add additive SSE event types only if needed for structured brief / analysis / compare state.

2. **Backend workflow router and brief loop** → `backend/agents/main_agent.py`, `backend/agents/prompts.py`, `backend/agents/tools.py`, possibly a new `backend/agents/workflow.py` → **tcw-backend**
   - Replace guided-path reliance on `_detect_conversation_mode` with explicit workflow/stage routing.
   - Maintain current provider abstraction and `ContentAgent` ownership of generated/advice text.
   - Add brief completeness logic: minimum fields are topic or existing content, content type, target
     readers, and purpose or reader outcome.
   - Ask one missing question per turn; allow skip/default; avoid the current "same topic 3 turns →
     propose" shortcut for guided workflows.
   - Extend proposal generation to carry full brief context.

3. **Improve-existing backend path** → `backend/agents/content_agent.py`, workflow helper/prompts, tool declarations if needed → **tcw-backend**
   - Analyze pasted content qualitatively: structure, clarity, target-reader ambiguity, code/link density,
     missing context, and likely rewrite direction.
   - Ask for missing reader / purpose / outcome before rewrite.
   - Generate improved Markdown only after user confirmation.
   - Produce a qualitative change summary for compare/apply; do not emit numeric scores.

4. **Generate-new backend path** → `backend/agents/content_agent.py`, workflow helper/prompts, tool declarations if needed → **tcw-backend**
   - Extract article brief from topic/notes.
   - Generate outline once minimum brief is complete.
   - Generate support suggestions for title, structure, clarity, technical accuracy, Markdown formatting,
     code readability, and conclusion.
   - Generate full Markdown only after explicit confirmation.

5. **Frontend workflow shell and guided intake** → `frontend/app/page.tsx`, `frontend/components/intent/**`, `frontend/hooks/useChatStream.ts`, new focused components under `frontend/components/workflow/` if useful → **tcw-frontend**
   - Add first-screen workflow selector.
   - Render improve-existing and generate-new guided panels in the left column.
   - Maintain `ArticleBrief` state client-side and include it in every relevant chat request.
   - Show one-at-a-time backend questions and editable brief fields.
   - Expand proposal cards to summarize full brief context.

6. **Editor actions and compare flow** → `frontend/components/output/**`, `frontend/hooks/**` → **tcw-frontend**
   - Add copy Markdown, local save, regenerate-with-feedback.
   - Add original vs improved compare view for improve-existing.
   - Keep manual editing as the canonical final path.
   - Store local drafts under a versioned localStorage key, e.g. `tech_content_drafts_v1`.

7. **Verification and documentation updates** → `docs/specs/003-workflow-guided-writing/testresults.md`, possible drift notes in skills if live code differs materially → **harness-engineering**
   - Run `testing.md` literally in containers where tooling is needed.
   - Record pre-existing lint debt separately from any new errors.

## Authorized Tier-2 actions
- Edit the files listed in the slices above.
- Add new frontend components/hooks under `frontend/components/workflow/` or adjacent existing folders
  if that keeps concerns clearer.
- Add new backend helper modules under `backend/agents/` if they keep `MainAgent` from growing too large.
- Update this spec's testing artifacts during Phase 6.
- Run containerized build/lint/smoke commands.

Not authorized by spec approval:
- Any git action: branch creation, branch switching, staging, commit, push, merge, rebase, reset.
- Any delete or overwrite of user data.
- Any new package installation or manifest change without dependency provenance approval.
- Any new crawler source, DB, or production publishing integration.

## Deviation log
- 2026-07-01 follow-up: tightened the guided intake UI after browser review by changing workflow
  select values from English labels to Japanese labels, adding existing `lucide-react` icons to the
  article type / code policy / diagram policy fields, and changing the model pill from generic `GPT`
  to `OpenAI GPT-4o`. No dependency was added.
- 2026-07-01 follow-up: removed the repeated left-panel product title/description, removed workflow
  explanatory subtitles under `新しく記事を作る` / `既存の記事を改善`, and strengthened guided-field labels
  from muted medium text to semibold ink text.
