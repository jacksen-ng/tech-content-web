# Fallback — 020-research-route-gitignore-fix

- **Status:** implemented
- **Spec:** 020-research-route-gitignore-fix

## Blast radius
- `.gitignore` semantics for directories named `research`.
- The deployed frontend service `tech-content-frontend` (one new route; no existing route touched).

## Detection signals
- `/research` still 404 after the deploy run completes.
- Deploy workflow fails on the fix commit.
- `git status` starts showing root `research/` data as untracked (pattern anchored wrongly).

## Rollback procedure
1. Route regression only (page broken but deploy green): redeploy the previous Cloud Run revision
   of `tech-content-frontend` (`gcloud run services update-traffic` to the prior revision) — this
   restores the pre-fix site (research 404s again, everything else intact).
2. Repo-side rollback: `git revert <fix-commit>` on `main` and push (per-action approval), which
   restores the old `.gitignore` and removes the route from the next build.
3. If root `research/` data ever shows as untracked: restore the `.gitignore` line to `/research/`
   (or revert), and verify with `git check-ignore research/README.md` before any further git action.

No data reversal needed — the change touches no runtime data, storage, or schema.
