# Test results — Workspace selector copy cleanup

- **Spec:** 039-workspace-selector-copy-cleanup
- **Date:** 2026-08-19

## Slice 1 — Remove selector helper copy

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Removed and retained strings match the approved copy set | Focused fail-fast `rg` script against `frontend/components/workflow/WorkflowPanel.tsx` | **PASS** | All four removed strings were absent; `どのように始めますか？`, `既存の記事を改善`, and `新しく記事を作る` remained. |
| Both workflow card bindings remain intact | Focused source inspection and exact `rg` checks | **PASS** | The buttons still call `onSelectWorkflow('improve_existing')` and `onSelectWorkflow('generate_new')`. |
| The local selector has the requested visual hierarchy | Rebuilt/recreated Docker frontend at `http://localhost:3000/workspace`, then Chrome DOM and viewport inspection | **PASS** | The affected area showed only the main question and two workflow titles; no removed helper text was rendered. The improve flow opened, and the existing `切替` control moved to the generate flow. |
| Frontend production build and TypeScript remain valid | `docker compose build frontend` | **PASS** | Next.js 16.1.3 compiled successfully, TypeScript completed, and `/workspace` was generated. |

## Quality and security gates

- `/code-review`: **UNAVAILABLE** in the current tool surface. Focused source inspection found only the
  approved removal of four static elements and one orphaned margin utility.
- `/security-review`: **UNAVAILABLE** in the current tool surface. The change adds no input, data flow,
  dependency, auth behavior, API call, secret, or executable content.
- Container lint: **PRE-EXISTING FAILURE**. `docker run --rm tcw-frontend-builder npm run lint` reported
  8 errors and 2 warnings outside `WorkflowPanel.tsx`; the changed file had no lint finding. These are
  residual repository issues and were not introduced by spec 039.

## Verification note

The first browser sequence incorrectly assumed `切替` returns to the entry selector. Live source and
DOM inspection showed that the existing control directly toggles between the two active workflows.
The test was corrected to verify the actual behavior; no product fix was required.
