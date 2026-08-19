# Testing — Workspace selector copy cleanup

Phase 6 runs this file top to bottom. A result is recorded only after its stated method executes.

## Slice 1 — Remove selector helper copy
- [x] The four removed strings are absent and the three retained headings remain in the selector source
  — verify with a focused `rg` check against `frontend/components/workflow/WorkflowPanel.tsx` that fails
  if any removed string remains or any retained string is missing.
- [x] Both card controls still call `onSelectWorkflow` with `improve_existing` and `generate_new`
  respectively — verify by static inspection of the focused component diff.
- [x] The initial workspace selector visually shows only the main question and the two card titles as
  text in the affected area — verify in a locally running frontend built and recreated with Docker.
- [x] TypeScript and the production frontend build remain valid — verify with the frontend Docker
  builder stage, never host `node_modules`.
