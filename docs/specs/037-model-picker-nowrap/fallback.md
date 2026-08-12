# Fallback — model picker single-line labels

Written before implementation, while calm. Every Git action or delete in this procedure still requires
its own explicit approval when executed.

## Blast radius
- Confined to the workspace model popover layout.
- A failure could make the menu unnecessarily wide, clip it, or misalign option contents. Provider
  values and selection callbacks are unchanged, so the fix cannot introduce an invalid provider.

## Detection
- Either model name wraps onto multiple lines.
- Menu width or row height changes when the selected provider changes.
- Icons, labels, or checks no longer line up, or the popover no longer stays right-anchored.
- Existing open, select, outside-click, Escape, focus, or disabled behavior regresses.

## Rollback procedure
1. Revert the approved Slice-1 commit after obtaining explicit approval for the Git revert.
2. Redeploy the preceding Vercel frontend deployment or ship the approved revert through the existing
   Git integration.
3. Confirm the previous picker behavior is restored in the running deployment; the original wrapping
   defect may return, but provider selection remains usable.

## Verified
- [ ] Procedure actually executed or rehearsed at least once.
