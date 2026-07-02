# Implementation — brief-assist UI

- **Proposed branch:** `codex/brief-assist-ui` (creating or switching branches is a git action and
  requires explicit per-action approval)

## Slices
1. **Shared brief suggestion contract** → `backend/api/schemas/chat.py`, `frontend/lib/types.ts` →
   **tcw-backend + tcw-frontend**
   - Add a workflow stage for brief suggestions, e.g. `brief_suggest`.
   - Add additive suggestion fields only if needed, preserving current chat compatibility.
   - Keep `ArticleBrief.reader_outcome` in the wire contract even though the UI hides it.

2. **Backend brief suggestion path** → `backend/agents/main_agent.py`, `backend/agents/workflow.py`,
   possibly `backend/agents/prompts.py` → **tcw-backend**
   - For `generate_new + brief_suggest`, ask the configured provider to infer structured candidates
     from the idea/fragments and existing brief.
   - Return topic / purpose / problem / solution / reader_outcome / suggested tools as structured
     data without generating the full article.
   - Add deterministic fallback candidates if provider JSON parsing fails.
   - Do not log full user fragments.

3. **Generate-new UI restructure** → `frontend/components/workflow/WorkflowPanel.tsx`,
   `frontend/app/page.tsx` → **tcw-frontend**
   - Add start selector for clear idea vs fragments.
   - Replace the duplicated `トピック` input with topic candidates plus custom entry.
   - Hide `読後にできること`.
   - Add audience chips, tool multiselect chips, and manual custom inputs.
   - Add suggestion chips for purpose/problem/solution.

4. **SSE event handling / state application** → `frontend/hooks/useChatStream.ts`,
   `frontend/app/page.tsx` → **tcw-frontend**
   - Capture suggestion payloads from SSE and merge them into selectable UI state.
   - Applying a suggestion updates `ArticleBrief` only when the user clicks it.
   - Continue using proposal cards for outline/full article confirmation.

5. **Verification and docs** → `docs/specs/004-brief-assist-ui/testresults.md` → **harness-engineering**
   - Run backend schema/suggestion smoke in Docker.
   - Run frontend build/lint in Docker.
   - Recreate the frontend container and verify in the in-app browser.

## Authorized Tier-2 actions
- Edit the files listed in the slices above.
- Add local helper components inside `frontend/components/workflow/` if needed.
- Add backend helper functions under `backend/agents/` if needed.
- Update this spec's test results after verification.
- Run Docker build/lint/smoke commands.

Not authorized by spec approval:
- Any git action: branch creation, branch switching, staging, commit, push, merge, rebase, reset.
- Any delete or overwrite of user data.
- Any package install or manifest change.
- Any new crawler source, DB, or production publishing integration.

## Deviation log
- Added a small additive SSE event, `brief_suggestions`, instead of overloading the existing `propose`
  event. This preserves the semantic difference between "fill the brief" and "generate the full
  article."
- Added `http://localhost:3107` to the explicit backend CORS allow-list so the local verification
  frontend served on port 3107 can call `/chat/stream`. Production Cloud Run origins remain explicit
  and unchanged.
