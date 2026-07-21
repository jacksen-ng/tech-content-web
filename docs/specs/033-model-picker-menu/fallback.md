# Fallback — model picker menu

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius
- Confined to the workspace left panel's モデル row. Worst case: the picker fails to open/close or a
  render error in that row. Model switching still has a fallback path (see rollback) and no other
  surface, no data, and no backend behaviour is affected.
- `provider` state, `onProviderChange`, and the wire `ChatRequest.provider` are unchanged, so a picker
  bug cannot send a wrong/invalid provider — it can only fail to change the (already-valid) current one.

## Detection
- Console error from `ModelSelector` on the workspace.
- Menu won't open, won't close, or the trigger doesn't reflect the chosen model.
- User report: モデル切り替えができない / メニューが閉じない.

## Rollback procedure
1. **Revert the Slice-1 commit** — restores the previous inline toggle button in `WorkflowPanel.tsx`
   and removes `ModelSelector.tsx`; model switching returns to the one-click `openai ⇄ claude` toggle.
   (Revert is a git action — approved per-action when executed.)
2. **Redeploy** the previous Cloud Run revision of `tech-content-frontend`, or push the revert through
   the per-target frontend deploy workflow; confirm the running container serves the reverted build
   (L-002).
3. **In-place mitigation (if revert is undesirable mid-demo):** wrap the picker so any thrown error
   falls back to rendering the old toggle button, shipped as a hotfix.

## Verified
- [ ] procedure actually executed or rehearsed at least once
