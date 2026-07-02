# Implementation — silent internal prompts

- **Proposed branch:** current branch only unless the user explicitly approves a branch operation.

## Slices
1. **Frontend send options** → `frontend/hooks/useChatStream.ts` → **tcw-frontend**
   - Add an optional send option for visible user-message behavior.
   - Add an optional action loading label for workflow requests.
   - Default remains visible for normal chat compatibility.
   - When silent, do not append the request `message` as a user bubble.
   - Still create an assistant placeholder for chat-mode responses.
   - Clear the loading label on `done` or request error.

2. **Workflow action wiring** → `frontend/app/page.tsx` → **tcw-frontend**
   - Mark structured button-driven actions as silent:
     - brief suggestion
     - outline generation
     - existing-content analysis
     - editor regeneration
   - Keep proposal confirmation draft generation silent through `confirmPropose`.
   - Pass action-specific Japanese loading labels for each structured action.

3. **Workflow loading UI** → `frontend/components/workflow/WorkflowPanel.tsx`,
   `frontend/components/output/OutputEditor.tsx`, `frontend/components/intent/PromptProposalCard.tsx`
   if needed → **tcw-frontend**
   - Render a small status row while an action label is active.
   - Use existing styling and lucide-react loading icon if an icon is needed.
   - Avoid progress bars because there is no trustworthy percentage from streaming.
   - Do not leave proposal cards with a permanent loading label after the article generation action starts.

4. **Verification docs** → `docs/specs/005-silent-internal-prompts/testresults.md` → **harness-engineering**
   - Record static checks, Docker checks, and browser verification.

## Authorized Tier-2 actions
- Edit `frontend/hooks/useChatStream.ts`.
- Edit `frontend/app/page.tsx`.
- Edit `frontend/components/workflow/WorkflowPanel.tsx`.
- Edit `frontend/components/output/OutputEditor.tsx` only if editor regeneration needs a visible loading label there.
- Edit `frontend/components/intent/PromptProposalCard.tsx` only to avoid stale loading copy.
- Add or update this spec's test result document.
- Run Docker build/lint and local browser verification.

Not authorized:
- Backend contract changes.
- New dependencies.
- Git actions.
- Deletes or overwrites of user data.

## Deviation log
Empty.
