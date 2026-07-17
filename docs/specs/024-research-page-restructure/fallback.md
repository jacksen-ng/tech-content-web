# Fallback — Research page restructure

## Blast radius

Cosmetic/structural only, `/research` route only. Worst case: broken JSX fails the
frontend build (caught in container build before any deploy).

## Detection

Container build failure, or visual defects on `/research` in the Phase 6 screenshot walk.

## Rollback procedure

1. `git revert` the commit (per-action approval) or restore
   `frontend/components/research/ResearchPage.tsx` + the `globals.css` block from the
   previous commit.
2. `docker compose up -d --build frontend`, hard refresh.
3. No data involved.

## Verified

- [ ] procedure actually executed or rehearsed at least once
