# Testing — research slide page

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Static slide route
- [x] `/slide` renders without a 404 — verify via browser navigation against the running frontend.
- [x] The deck contains 9 slides and progress text such as `01 / 09` — verify via browser DOM/state check.
- [x] `次へ`, `戻る`, right-arrow, and left-arrow navigation work — verify via browser interaction.

## Slice 2 — Presentation content and guardrails
- [x] The slides cover background, problem, purpose, analysis design, expected contribution, proposed system, system overview, app workflow, and significance — verify via browser text check.
- [x] The slide copy contains no invented coefficients, p-values, percentages, engagement scores, or predicted likes — verify via static text search and browser check.
- [x] No dependency manifest, lockfile, backend, or workflow file changed — verify via static diff review.

## Slice 3 — Build and visual verification
- [x] Frontend production build passes inside Docker — verify via `docker compose build frontend`.
- [x] Frontend lint is executed inside Docker and any failures are recorded — verify via Docker lint command output.
- [x] The rebuilt app is run in a container and `/slide` is visually inspected — verify via browser screenshot.
