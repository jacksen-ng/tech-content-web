# Fallback — OpenAI provider icon

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a circuit-breaker trip or a post-ship failure.

## Blast radius
If the dependency or import fails, the frontend build breaks and the demo UI cannot ship. If the brand icon usage is judged inappropriate later, the model button can return to the generic lucide `Bot` icon without changing behavior.

## Detection
- `docker compose build frontend` fails with a missing import or type error.
- Browser smoke check does not render the model button.
- The icon appears visually too prominent or reads as app branding rather than provider identification.
- `npm audit` reports actionable issues for the new dependency.

## Rollback procedure
1. Revert `WorkflowPanel` to import and render `Bot` from `lucide-react`.
2. Remove `react-icons` from `frontend/package.json` and `frontend/package-lock.json`.
3. Rebuild the frontend image with `docker compose build frontend`.
4. Recreate the frontend container and re-run the browser smoke check.

## Verified
- [ ] procedure actually executed or rehearsed at least once
