# Fallback — workflow-guided writing

Written BEFORE implementation, while calm. Executed only with the required per-action approvals.

## Blast radius
- The main workspace writing flow could become unusable if workflow routing, SSE handling, or client
  state breaks.
- Existing free-form chat, proposal confirmation, and Markdown draft streaming could regress.
- Local draft saving could store malformed drafts or stale data in the browser.
- Backend prompt changes could increase LLM calls or create loop behavior that asks too many questions.
- Library and Style Guide pages should be unaffected; if they break, treat that as unintended frontend
  regression.

## Detection
- `docker compose build frontend` or `docker compose build backend` fails.
- Browser cannot reach the first workflow selector or crashes during workflow selection.
- `/chat/stream` emits errors for existing minimal requests.
- Generate-new or improve-existing loops ask repeated questions without reaching outline / advice.
- Full article generation happens without explicit user confirmation.
- UI displays engagement scores, predicted likes, coefficients, R², p-values, or other study numbers.
- Copy/save/regenerate buttons do not operate on the visible editor content.
- User reports that pasted content or generated drafts appear in logs.

## Rollback procedure
1. Stop implementation and identify the last green slice boundary from `testresults.md`.
2. If the failure is frontend-only and backend remains compatible, temporarily hide the workflow selector
   and route users back to the previous two-column free-form chat flow.
3. If the failure is backend contract-related, restore the previous `/chat/stream` schema and event
   handling while keeping any frontend changes disabled.
4. Clear or ignore localStorage drafts only with explicit user consent; do not delete stored browser data
   automatically.
5. For deployed failures, redeploy the previous Cloud Run frontend and/or backend revision. This is an
   operational action and needs explicit approval when executed.
6. If source control rollback is needed, request explicit approval for the exact git revert or branch
   operation before running it.

## Verified
- [ ] procedure actually executed or rehearsed at least once
