# Fallback — Homepage title-first copy

## Blast radius

The change affects only homepage copy hierarchy and spacing. Incorrect removal could hide useful card
descriptions or leave excessive gaps; routes and application functionality should remain unaffected.

## Detection

- A requested card description is missing.
- Workflow steps still render.
- The hero or section headings disappear.
- Removed paragraphs leave visibly broken spacing.
- Build or browser checks fail.

## Rollback procedure

1. Stop the rollout and leave backend/data services unchanged.
2. With explicit approval, restore only the spec-015 homepage JSX and CSS edits.
3. Run `docker compose build frontend`.
4. Run `docker compose up -d --build frontend`.
5. Hard-refresh `/` and verify the previous spec-014 homepage returns.

## Verified

- [ ] Procedure executed or rehearsed.
