# Implementation — 020-research-route-gitignore-fix

- **Status:** implemented
- **Spec:** 020-research-route-gitignore-fix

## Slices

### Slice 1 — Anchor the gitignore pattern
- Edit `.gitignore`:
  - `research/` → `/research/`
  - delete lines `!docs/research/` and `!docs/research/**` (redundant once anchored)
- Touched surfaces: repo config only.

### Slice 2 — Track the research route files and ship
- `git add .gitignore frontend/app/research/page.tsx frontend/components/research/ResearchPage.tsx`
- Commit (fix type, single line, per `/git-commit` style), push to `main`.
- Push triggers `.github/workflows/deploy-frontend.yml` (paths filter `frontend/**` matches).
- Every git action above is per-action user approval (dead rule) — this spec does NOT pre-approve them.

## Proposed branch
None — fix lands on `main` directly (repo's existing single-branch flow), pending per-action approval.

## Tier-2 actions this spec authorizes
- The `.gitignore` file edit in Slice 1.
- Writing `testresults.md` during verification.

## Deviation log
(empty)
