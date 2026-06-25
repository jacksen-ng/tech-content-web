# Fallback — frontend UX polish (workspace)

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius
The entire workspace appearance changes. Logic is untouched, so the risk is visual/interaction
regression, not data loss: a broken layout, an unreadable contrast pair, a quick-start chip that
fails to prefill, or the build failing on a Tailwind v4 token typo. Because tokens land in
`globals.css`, a bad token value can degrade every screen at once.

## Detection
- `npm run build` / `npm run lint` fails (caught at the Phase-6 whole-feature gate, pre-deploy).
- `/run` visual check shows a regression (broken column, illegible text, missing control).
- After ship: the deploy-frontend health step passes but the page looks broken — caught on manual open.

## Rollback procedure
1. Per failing slice during dev: `git restore` the slice's files (per-action approval) — slices are
   independent, so revert only the broken one and keep the green slices.
2. Post-commit: `git revert <sha>` of the offending slice/commit (per-action approval).
3. If already deployed: redeploy the previous frontend Cloud Run revision —
   `gcloud run services update-traffic tech-content-frontend --region asia-northeast1 --to-revisions <PREV>=100`
   (per-action approval).
4. Re-run `/run` to confirm the workspace renders and the locked flows work.

## Verified
- [ ] procedure actually executed or rehearsed at least once
