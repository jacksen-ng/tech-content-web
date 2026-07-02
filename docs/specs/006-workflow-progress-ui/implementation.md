# Implementation — workflow progress UI

- **Proposed branch:** current branch only unless the user explicitly approves a branch operation.

## Slices
1. **Message visibility model** → `frontend/hooks/useChatStream.ts`, `frontend/lib/types.ts` → **tcw-frontend**
   - Distinguish workflow-visible result messages from normal chat transcript messages.
   - Suppress brief-suggestion-only assistant placeholders from the visible workflow result when useful content is already represented by brief fields.
   - Keep proposal, source, provider-switch, and error state propagation intact.

2. **Workflow result rendering** → `frontend/components/workflow/WorkflowPanel.tsx` and existing intent/output child components as needed → **tcw-frontend**
   - Replace the generic `ConversationList` placement under the workflow form with a workflow result surface.
   - Render outline/analyze/propose results as compact cards.
   - Reuse `PromptProposalCard` for accept / decline actions.
   - Reuse `MessageSources` for source pills.

3. **Page wiring** → `frontend/app/page.tsx` → **tcw-frontend**
   - Ensure brief suggestion, outline, and analysis actions pass enough context to classify the resulting UI.
   - Preserve existing silent internal prompt behavior from spec 005.

4. **Verification docs** → `docs/specs/006-workflow-progress-ui/testresults.md` → **harness-engineering**
   - Record static checks, Docker build/lint checks, and manual/browser verification.

## Authorized Tier-2 actions
- Edit `frontend/hooks/useChatStream.ts`.
- Edit `frontend/lib/types.ts`.
- Edit `frontend/components/workflow/WorkflowPanel.tsx`.
- Edit `frontend/components/intent/ConversationList.tsx` only if narrowing it to true chat messages is cleaner.
- Edit `frontend/app/page.tsx`.
- Add or update `docs/specs/006-workflow-progress-ui/testresults.md`.
- Run Docker-based frontend build/lint and local browser verification.

Not authorized:
- Backend API changes.
- Dependency additions or lockfile changes.
- Git actions.
- Deletes or overwrites of user data.
- Any quality-number or engagement-scoring UI.

## Deviation log
- Added left-panel auto-scroll when workflow status/results change so generated progress and proposal cards are immediately visible after long brief forms.
