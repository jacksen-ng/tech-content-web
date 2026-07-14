# Fallback — Apple-inspired homepage

Written before implementation. Every git action or delete in this procedure still requires its own
explicit approval when executed.

## Blast radius
- A shell-selection bug could hide navigation, constrain the homepage to the application viewport, or
  break scrolling on existing pages.
- A route-link bug could prevent users from reaching the existing writing workspace.
- Global visual-token changes could reduce contrast or unintentionally restyle existing workspace,
  library, style-guide, onboarding, editor, or modal surfaces.
- The backend, stored drafts, user profile, data sources, and API contracts are not affected.

## Detection
- `/` does not scroll as a document, does not show the hero, or shows the application navbar.
- `/workspace` lacks the workflow selector or editor, or opens the homepage.
- Existing application pages lose their navbar, full-height layout, or active-tab indication.
- Docker build fails, the frontend container is unhealthy, browser console errors appear, or the live
  browser still serves the old interface after recreation and hard refresh.

## Rollback procedure
1. Stop rollout and leave backend and crawler services unchanged.
2. With explicit approval, revert only the frontend files belonging to spec 012 to their previously
   recorded content; do not reset or discard unrelated worktree changes.
3. Run `docker compose build frontend` and confirm the previous frontend builds in Linux.
4. Run `docker compose up -d --build frontend` to recreate the frontend container.
5. Hard-refresh `/` and verify that the previous workspace entry, application navigation, onboarding,
   streaming, and editor are restored.
6. If already deployed, route traffic to the previous healthy Cloud Run frontend revision; deployment
   and traffic changes require separate explicit approval.

## Verified
- [ ] Procedure actually executed or rehearsed at least once.
