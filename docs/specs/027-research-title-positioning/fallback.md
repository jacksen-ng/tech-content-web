# Fallback — Shorten research title and consolidate positioning

## Blast radius

Only the `/research` hero and section 04 copy/layout. A JSX error can block the frontend build; a
copy/layout error can make the thesis positioning misleading or difficult to scan.

## Detection

- Frontend build or changed-file lint failure.
- Hero title differs from the approved text or wraps mid-phrase at 1280px.
- Section 04 has other than one table / five rows, loses the bounded search-scope wording, or hides
  subsequent research sections.

## Rollback procedure

1. Stop before deployment.
2. Restore the previous hero and section 04 from the pre-change file content using a scoped patch.
3. Re-run the frontend container build and 1280px browser verification.
4. If a later Git revert is requested, obtain explicit per-action approval before running it.

## Verified

- [ ] Procedure actually executed or rehearsed at least once.
