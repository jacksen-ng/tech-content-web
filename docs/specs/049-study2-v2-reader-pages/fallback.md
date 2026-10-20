# Fallback — Study 2 v2 reader pages

## Blast radius
Six new public, noindex URLs. No app code changes; existing pages untouched.

## Detection
T5 fails (404 or byte mismatch), or a reader reports a broken page.

## Rollback procedure
1. A wrong page: regenerate it and push again (approval per task).
2. Everything wrong: `git revert <spec 049 commit>` and push (user approval); Vercel redeploys.
   Removing the files is a delete and needs the user's per-action approval.

## Verified
- [ ] procedure actually executed or rehearsed at least once (not needed: no failure; revert range is the single commit 64440ac)
