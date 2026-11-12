# Fallback — Study 3 template comparison

## Blast radius
Four new public noindex pages. No app code changes; pages 13-15 untouched.

## Detection
T7 fails, or a reader reports a broken page.

## Rollback procedure
1. A wrong page: re-render it and push again (within this task's approval).
2. Everything wrong: `git revert <spec 052 commit>` and push (user approval). The form is rebuilt by
   re-running the previous script (`output/study3/build_form.gs`).

## Verified
- [ ] procedure actually executed or rehearsed at least once (not needed: no failure; revert range is the single commit 86d79f7)
