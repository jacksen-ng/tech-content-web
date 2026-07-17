# Fallback — 021-research-positioning-section

- **Status:** implemented
- **Spec:** 021-research-positioning-section

## Blast radius
- `frontend/components/research/ResearchPage.tsx` only; the `/research` route's render.
  No other route, no CSS, no backend surface.

## Detection signals
- `/research` fails to render or shows a client error after deploy.
- Section numbering visibly wrong (duplicate/skipped numbers).
- Copy deviates from the approved design.md.

## Rollback procedure
1. Deployed regression: shift Cloud Run traffic back to the previous
   `tech-content-frontend` revision (restores the pre-change page).
2. Repo-side: `git revert <commit>` on `main` and push (per-action approval), removing the
   section and restoring numbering.
3. Local-only failure (before any push): edit the file back per design.md or restore from
   HEAD (`git checkout -- frontend/components/research/ResearchPage.tsx` — a discard, so it
   waits for explicit per-action approval).

No data, storage, or schema involved.
