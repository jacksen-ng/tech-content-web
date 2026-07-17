# Testing — Homepage focus entrance and navbar CTA

Phase 6 runs this file top to bottom. Repository-wide and changed-file lint are reported separately
per L-006.

## Slice 1 — Shared public navigation hierarchy

- [x] `/` and `/research` show exactly one secondary `研究について` link and one primary
  `記事を書き始める` action in the public navbar — verify via browser DOM and screenshots.
- [x] `研究について` opens `/research` and `記事を書き始める` opens `/workspace` — verify via
  browser navigation.
- [ ] The research current-page treatment remains quiet and the workspace action remains the only black
  primary action — verify via computed styles and screenshot.
- [ ] Keyboard focus and immediate interaction remain available during homepage entry — verify via browser
  focus/enabled-state and link activation.

## Slice 2 — Focus entrance replacement

- [ ] Title lines animate with opacity, blur, and scale only; no vertical translation or highlight sweep
  remains — verify via focused source scan and early/final browser computed-style samples.
- [ ] Both existing orbs fade and expand once, and every entrance animation iteration count is `1` — verify
  via computed animation styles.
- [ ] The exact title remains one semantic `h1` with two complete visual lines, and product content remains
  below the 1280 × 720 first fold — verify via DOM bounds and screenshot.
- [x] Reduced-motion CSS removes navigation, orb, and title animation; server HTML contains no hidden inline
  initial state — verify via media-query source inspection and `curl`.

## Slice 3 — Regression, quality, and security

- [x] Frontend production build succeeds — verify via `docker compose build frontend`.
- [x] Running frontend is recreated and healthy — verify via `docker compose up -d --build frontend` and
  `docker compose ps frontend`.
- [x] Changed TS/TSX files pass focused ESLint in the frontend builder image — verify via scoped ESLint.
- [x] Repository-wide lint is run and inherited findings are recorded separately — verify via container
  project lint output.
- [ ] `/`, `/research`, and `/workspace` show no application-origin browser errors — verify via browser
  console inspection.
- [x] No dependency/lockfile, backend, unsafe HTML, secret, quality-number, or research-content change is
  present — verify via focused scans.
- [x] Formal `/code-review` and `/security-review` availability is checked and any gap is recorded rather
  than reported as passed — verify in `testresults.md`.
