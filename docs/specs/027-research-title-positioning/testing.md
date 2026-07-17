# Testing — Shorten research title and consolidate positioning

## Slice 1 — Hero title

- [x] Exact short title renders on `/research` — verify via focused source scan and browser DOM.
- [x] The phrase-level line break is stable at 1280 × 720 — verify via browser screenshot.

## Slice 2 — Positioning consolidation

- [x] Section 04 renders exactly one comparison table and five data rows — verify via browser DOM.
- [x] The English-centred / bounded Japanese-gap / Japanese-writing-support copy matches design.md —
  verify via focused source scan and browser DOM.
- [x] The second table and both three-card grids no longer render in section 04 — verify via browser DOM
  counts and screenshot.
- [x] Other research sections and all existing result numbers remain unchanged — verify via focused diff
  review and DOM heading/result checks.

## Slice 3 — Frontend correctness

- [x] Frontend production build passes — verify with `docker compose build frontend`.
- [x] Project-wide lint is run in the frontend container and inherited findings are reported separately —
  verify with the repository lint command in Docker.
- [x] Changed-file lint passes in the frontend container — verify with ESLint scoped to
  `components/research/ResearchPage.tsx`.
- [x] Focused correctness/security scan finds no unsafe HTML, new external data flow, dependency,
  secret, or fabricated numeric claim — verify via source scan and manual review.
