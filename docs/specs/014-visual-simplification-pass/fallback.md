# Fallback — Visual simplification pass

## Blast radius
- Navbar simplification affects every route and could reduce contrast or shift content vertically.
- Single-frame workspace ownership could break clipping, column scrolling, divider alignment, or modal
  layering.
- Homepage copy removal could create excessive empty space or remove a necessary product explanation.
- No backend, API, storage, data, or workflow behavior is changed.

## Detection
- Navigation appears unreadable, covers content, loses active/focus state, or routes incorrectly.
- Workspace shows double frames, no divider, clipped content, unexpected horizontal scrolling, or broken
  independent vertical scrolling.
- Homepage has broken spacing, missing core section headings, lost CTA routes, or empty structural gaps.
- Docker build fails, container is unhealthy, or application-origin browser errors appear.

## Rollback procedure
1. Stop rollout and leave backend/data services unchanged.
2. With explicit approval, restore only spec-014 files to their spec-013 content without discarding
   unrelated worktree changes.
3. Run `docker compose build frontend`.
4. Run `docker compose up -d --build frontend`.
5. Hard-refresh `/`, `/workspace`, `/library`, and `/style-guide`; verify the spec-013 floating shell,
   two workspace frames, and previous homepage copy return.
6. If deployed, routing traffic to an earlier Cloud Run revision requires separate explicit approval.

## Verified
- [ ] Procedure actually executed or rehearsed at least once.
