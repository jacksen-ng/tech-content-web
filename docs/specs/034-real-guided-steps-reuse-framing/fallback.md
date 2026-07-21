# Fallback — Real guided-writing middle steps + reuse-oriented framing

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius
- Confined to the guided-writing chat path (`_stream_workflow` improve_existing + generate_new
  middle steps) and three prompt strings.
- Worst realistic failures: (a) a new LLM middle step raises an unhandled error and breaks the
  guided flow; (b) a new prompt makes the model emit off-domain or lower-quality analysis/outline;
  (c) the wording sweep leaves a broken `{placeholder}` and `str.format` throws at prompt assembly.
- Not touched: final article generation, corpus grounding, tool gating, the crawler, the frontend,
  deploy config. A failure here cannot corrupt data or persistence (in-memory sessions only).

## Detection
- Guided flow returns an error event / empty analysis instead of prose (observed in `/verify` runs
  or by the demo user).
- `str.format` KeyError / IndexError at startup or first chat turn (caught by the Slice 1 import
  test before ship).
- Analysis or outline text reads generic/unchanged across different inputs (regression to the
  static behavior — means the fallback is firing every call; check provider logs for the warning).
- Any numeric score appearing in a middle-step output (red-line violation).

## Rollback procedure
1. Fastest: the change is additive — each `_suggest_*` method already falls back to its static
   helper on error. If only the LLM path misbehaves, force the fallback by reverting the two
   call-site edits in `main_agent.py` (`_stream_workflow`) so the branches call the static helpers
   directly again; leave the new helpers/prompts in place, dormant. (Edit, no git action implied.)
2. Full revert: `git revert <range>` for this spec's commits (per-action approval at execution)
   to restore the static middle steps and the prior wording.
3. Wording-only issue (broken placeholder): re-edit the offending prompt line; re-run the Slice 1
   import + format check.
4. No Cloud Run redeploy or data reversal is required — this is app-logic + prompt text only. If
   already deployed and broken, redeploy the previous backend revision via the normal deploy
   workflow (tcw-cloud-infra) as the outer safety net.

## Residual risk (accepted)
- The `contains_forbidden_score` guard (finding [3]) is best-effort pattern matching. A model could
  phrase a quality/engagement number in a shape the regex does not match (e.g. spelled-out numerals
  or an unusual score label). The prompt-level ban is the first line; the regex is the second; the
  static fallback is the floor. If a novel score phrasing is observed in the wild, extend
  `_FORBIDDEN_SCORE_RE` in `workflow.py` — do not remove the guard.

## Verified
- [ ] procedure actually executed or rehearsed at least once
