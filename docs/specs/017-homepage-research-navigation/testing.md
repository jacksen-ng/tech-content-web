# Testing — Homepage research navigation

Phase 6 runs this file top to bottom. Repository-wide and changed-file lint results are reported
separately per L-006.

## Slice 1 — Shared public navigation and shell routing

- [x] `/` shows the brand plus only `研究について` in the fixed marketing navigation — verify via browser
  DOM/link inspection and desktop screenshot.
- [x] `研究について` opens `/research`, and the brand returns to `/` — verify via browser navigation.
- [x] `/research` uses the marketing presentation while `/workspace`, `/library`, `/style-guide`, and
  `/slide` retain the application shell — verify via browser route inspection.
- [x] Navigation focus, hover, and current-page states remain visible — verify via keyboard/browser check.

## Slice 2 — Title-only homepage and scroll chapters

- [x] At the supported desktop viewport, only the approved title appears in the first content viewport;
  no CTA, subtitle, preview, or next section crosses the fold — verify via viewport screenshot and DOM
  bounding-box inspection.
- [x] Product, specialization, workflow, research, and final-action content render in the approved order
  as separate chapters — verify via full-page screenshot and DOM headings.
- [x] Chapters reveal when entering the viewport without scroll snapping or blocked scrolling — verify via
  manual scroll and computed-style inspection.
- [ ] Reduced-motion mode shows all chapters without transform animation — runtime media emulation was
  unavailable; the `useReducedMotion` branch and no-scroll-snap source path were inspected instead.

## Slice 3 — Real workspace preview

- [x] The preview image was captured from the current `/workspace` new-article brief-suggestion state and
  contains only synthetic demo content — verify by comparing the source route screenshot with the saved
  asset and inspecting visible strings.
- [x] The homepage contains no hand-built workspace form/editor preview markup or obsolete preview CSS —
  verify via focused `rg` source scan.
- [x] The screenshot preserves aspect ratio, has Japanese alt text, and remains legible at the supported
  desktop width — verify via DOM/image properties and screenshot.

## Slice 4 — Research page

- [x] `/research` contains background, purpose/question, design, completed findings, system connection,
  significance, limitations/future work, and references — verify via heading/text inspection.
- [x] Exact research claims and references match the current curated repository sources — verify via
  side-by-side source review.
- [x] The page explicitly distinguishes community response from quality and associations from causality —
  verify via focused copy scan.
- [x] No quality/engagement score, likes prediction, causal optimization instruction, raw study data,
  local-only code, or copied generated study figure appears — verify via source/asset scans and browser DOM.
- [x] Research reference links and the closing `/workspace` action have correct destinations — verify via
  browser link inspection.

## Slice 5 — Regression, quality, and security

- [x] Frontend production build succeeds — verify via `docker compose build frontend`.
- [x] Running frontend is recreated and healthy — verify via `docker compose up -d --build frontend` and
  `docker compose ps frontend`.
- [x] Changed TS/TSX files pass focused ESLint in the frontend container/build image — verify via scoped
  container ESLint command.
- [x] Repository-wide lint is run and inherited findings are recorded separately — verify via container
  project lint output.
- [x] `/`, `/research`, `/workspace`, and `/slide` show no application-origin browser errors — verify via
  browser console inspection.
- [x] No dependency/lockfile, backend, unsafe HTML, secret, personal data, or fabricated score change is
  present — verify via focused manifest/source scans without performing git operations.
- [x] Formal `/code-review` and `/security-review` availability is checked; if unavailable, the gap and
  focused local checks are recorded rather than reported as passed — verify in `testresults.md`.
