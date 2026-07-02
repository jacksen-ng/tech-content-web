# Fallback — research slide page

Written before implementation, while calm. Executed with per-action approvals on a circuit-breaker trip or post-ship failure.

## Blast radius
- `/slide` may fail or show an unpolished presentation page.
- The main workspace, backend, crawler, and data layer should remain unaffected.
- If route-level code breaks the frontend build, the deployed frontend cannot update.

## Detection
- `/slide` returns 404 or crashes.
- Slide navigation does not work.
- Text overflows or becomes unreadable in a desktop browser.
- The page contains unsupported numerical claims or prediction language.
- Docker frontend build fails.

## Rollback procedure
1. Stop implementation and report the failing criterion with evidence.
2. Revert only `frontend/app/slide/page.tsx` and this spec's result-doc changes after explicit approval for the git action or manual rollback action.
3. Rebuild the frontend image in Docker.
4. Run the frontend container and confirm the main workspace still loads.
5. If already deployed, redeploy the previous Cloud Run frontend revision after explicit approval.

## Verified
- [ ] procedure actually executed or rehearsed at least once
