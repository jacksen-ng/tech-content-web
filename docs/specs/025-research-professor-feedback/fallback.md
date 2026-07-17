# Fallback — Research page: professor feedback round

## Blast radius
Cosmetic/content, `/research` only; worst case broken JSX caught at container build.

## Detection
Build failure or visual defects in the screenshot walk.

## Rollback
1. `git revert` the commit (per-action approval), `docker compose up -d --build frontend`.
2. No data involved.

## Verified
- [ ] procedure rehearsed
