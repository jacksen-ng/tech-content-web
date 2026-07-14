# Fallback — Unified application visual system

Written before implementation. Every git action or delete in this procedure still requires its own
explicit approval when executed.

## Blast radius
- Shared shell or global-token errors could affect all internal routes and overlays.
- Workspace styling changes could hide or disable an existing workflow control even when callbacks and
  state remain intact.
- Library presentation changes could obscure legitimate loading, error, empty, count, or link data.
- Slide outer-shell changes could constrain the presentation canvas or interfere with navigation.
- Backend behavior, article data, stored drafts, user profile schema, and API contracts are not touched.

## Detection
- Internal pages lose the shared header, overflow their viewport, or cannot scroll their intended panel.
- A workspace action, editor tab, provider row, modal control, library link, or slide navigation control
  is missing, disabled unexpectedly, or inaccessible by keyboard.
- Homepage styling regresses because a shared token or selector is too broad.
- Docker build fails, frontend container is unhealthy, browser console errors appear, or the live
  container still serves the earlier visual system after recreation and hard refresh.

## Rollback procedure
1. Stop rollout and leave backend, crawler, data, and storage untouched.
2. With explicit approval, restore only spec-013 frontend files to their spec-012 content; preserve
   unrelated worktree edits and do not use a destructive repository reset.
3. Run `docker compose build frontend` and confirm the spec-012 frontend builds in Linux.
4. Run `docker compose up -d --build frontend` to recreate the frontend container.
5. Hard-refresh `/workspace`, `/library`, `/style-guide`, and `/slide`; verify the previous shell,
   workspace actions, library states, style-guide placeholders, overlays, and slide controls return.
6. If already deployed, route traffic to the previous healthy Cloud Run frontend revision; deployment
   and traffic changes require separate explicit approval.

## Verified
- [ ] Procedure actually executed or rehearsed at least once.
