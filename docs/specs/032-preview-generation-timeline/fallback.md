# Fallback — preview generation timeline

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius
- Confined to the `/workspace` right editor column during draft / rewrite generation.
- Worst realistic failure: a render error in `GenerationTimeline` blanks or crashes the preview area
  while a generation is running. The article still arrives in state (`draftOutput`) and reappears once
  the timeline unmounts (editor non-empty), so no user content is lost.
- Backend risk is minimal: `phase` events are additive and ignored by any consumer that lacks a case;
  the emission adds a few `yield`s around unchanged blocking calls, so a bug there could at worst
  mis-order or omit an event, not change the generated article.
- No data, crawler, GCS, secrets, or persistence surface is touched — nothing to reverse there.

## Detection
- Browser console error originating in `GenerationTimeline` during generation.
- Blank / frozen preview area while `生成中`, or the article failing to appear after `done`.
- SSE trace showing malformed or mis-ordered `phase` events (backend regression).
- User report: "生成中に画面が真っ白 / 進捗が出ない".

## Rollback procedure
1. **Frontend-only revert (first resort, low risk).** Revert the Slice-2 commit(s) — the
   `GenerationTimeline` render branch in `OutputEditor.tsx` plus the component and prop threading.
   This returns the preview to the existing streaming pill. The backend `phase` events remain emitted
   but become harmless no-ops. (Revert is a git action — approved per-action when executed.)
2. **Full revert.** If the backend emission is implicated, also revert the Slice-1 commit(s) in
   `main_agent.py` / `chat.py` / `schemas/chat.py`. The draft / rewrite path returns to its exact
   prior behaviour.
3. **Redeploy.** Redeploy the previous Cloud Run revision of `tech-content-frontend` (and
   `tech-content-backend` if Slice 1 was reverted) — or push the revert through the normal
   per-target deploy workflow. Confirm the running container serves the reverted build (L-002).
4. **Minimal in-place mitigation (if revert is undesirable mid-demo).** Guard the timeline branch so
   any thrown error falls back to the pill (try/catch or an error boundary around
   `GenerationTimeline`), shipped as a hotfix — keeps the feature off the critical path without a full
   revert.

## Verified
- [ ] procedure actually executed or rehearsed at least once
