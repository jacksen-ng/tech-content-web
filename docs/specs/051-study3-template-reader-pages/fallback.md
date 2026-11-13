# Fallback — Study 3 template reader pages

## Blast radius
Three new public noindex pages; twelve old reader pages removed. No app code changes.

## Detection
T7 fails, or a reader reports a broken page.

## Rollback procedure
1. A wrong article: regenerate or re-render it and push again (within this task's approval).
2. Old pages needed again: `git revert <spec 051 commit>` restores 1-12 (user approval for the
   revert and push).

## Verified
- [ ] procedure actually executed or rehearsed at least once (not needed: no failure; revert range is the single commit 699218a)

## Partial rollback (2026-11-13)
The user asked to keep the study 2 v2 reader pages online. `/r/7.html`-`/r/12.html` were restored
byte for byte from `699218a^` (the fallback procedure above, limited to six files). `/r/1`-`/r/6`
(the superseded pilot) stay deleted at the user's request.
