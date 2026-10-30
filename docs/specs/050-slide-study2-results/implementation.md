# Implementation — Add study 2 results to the /slide deck

- **Status:** implemented (2026-10-30)
- **Spec:** 050-slide-study2-results
- **Branch:** none; commit to `main` as in specs 046-049, only with the user's approval for this task.
- **Domain skill:** tcw-frontend.

## Slice 1 — Deck content
- `frontend/app/slide/page.tsx`: update slides 1 and 4; add slide kinds `experiment`,
  `evaluation`, `voices` with their data arrays (`experimentConditions`, `experimentFacts`,
  `evaluationMetrics`, `bestArticle`, `readerVoices`) and render branches; extend `SlideIcon`.
  The evaluation numbers live in one array with the values from `results.json` (two decimals),
  formatted to one decimal at render time, so the test can compare source values directly.
- AGENTS.md line 27 and CLAUDE.md §1: one-line note that `/slide` is a 15-slide exception approved
  on 2026-10-30 (spec 050), and drop CLAUDE.md's stale "`/slide` still carries the pre-025 title".

## Slice 2 — Verify and ship
- Deck check script (scratchpad, Python in `python:3.12-slim`) per testing.md.
- Frontend lint and production build in `node:24-slim` with the `tcw-auth042-node-modules` volume
  on a scratch copy (as spec 049).
- Visual check in Chrome against a local production server in a container.
- Commit and push only with the user's approval; then check production.

## Authorized Tier-2 actions
Edit `frontend/app/slide/page.tsx`, AGENTS.md line 27, CLAUDE.md §1, this spec's docs; run
containers and Chrome; write scratchpad scripts. No deletes. Git actions only as the user approves.

## Deviation log
- 2026-10-30, slice 1: at 1280 x 800 slides 13 and 14 were 36 and 68 px taller than the existing
  560 px slides, clipping the card top. Mechanics-only fix keeping the approved content: tighter
  spacing on slide 13; on slide 14 良かった点 and 気になった点 sit side by side inside each card,
  and two summaries were shortened to avoid awkward wraps (`要点ごとに分かれている`,
  `具体例が少ない`). design.md updated to match.
