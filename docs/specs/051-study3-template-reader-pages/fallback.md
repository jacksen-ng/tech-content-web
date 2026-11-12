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
