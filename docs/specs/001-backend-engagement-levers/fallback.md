# Fallback — backend engagement levers in content prompts

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius
Only the wording of generated drafts and advice. No API, SSE, data, or schema change. Worst case:
the new guidance skews output (e.g. too few code examples, over-structured headings) or — the red-line
failure — a study number leaks into user-facing text.

## Detection
- Drafts read worse than before (awkward structure, missing code where code is expected).
- Any digit / coefficient from the study appears in user-facing output (red-line breach — treat as P0).
- Surfaced during Phase 6 manual read, or by the user during demo.

## Rollback procedure
1. Revert the slice commit: `git revert <sha>` (per-action approval at execution).
2. If already deployed: redeploy the previous backend Cloud Run revision —
   `gcloud run services update-traffic tech-content-backend --region asia-northeast1 --to-revisions <PREV>=100`
   (per-action approval).
3. Re-confirm drafts no longer contain the regression / leaked number.

## Verified
- [ ] procedure actually executed or rehearsed at least once
