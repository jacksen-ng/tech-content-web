# Testing — Homepage entrance animation

Phase 6 runs this file top to bottom. Repository-wide and changed-file lint results are reported separately per
L-006. Timing is evaluated from the authored transition values and browser observation rather than frame-perfect
video measurement.

## Slice 1 — Accessible hero entrance component

- [x] The normal-motion animation targets navigation, both existing orbs, and the two semantic title lines, then
  reaches a stable final state in approximately 0.9 seconds — verify via focused source inspection and browser
  observation after a hard reload.
- [x] The title remains one `h1` with the exact approved Japanese copy and explicit two-line structure — verify via
  DOM text/structure inspection and a 1280 × 720 screenshot.
- [x] Reduced-motion handling bypasses all entrance transforms, scale changes, masks, and the highlight sweep —
  verify via browser media emulation when available plus `useReducedMotion` branch and CSS media-query inspection.
- [x] Motion does not delay or disable navigation interaction — verify via immediate keyboard focus and link
  activation during/after page entry.

## Slice 2 — Homepage integration and styling

- [x] The second line receives one subtle, non-looping highlight sweep and no entrance element has an infinite
  animation — verify via computed animation/transition inspection and focused source scan.
- [x] After entry, the first viewport contains only the exact two-line title and the next product chapter remains
  below the fold — verify via 1280 × 720 screenshot and DOM bounding-box inspection after the animation settles.
- [x] Navigation styling/destinations and below-fold chapter reveal behavior remain unchanged — verify via browser
  link inspection and scrolling into the product and following sections.
- [x] No new label, icon, CTA, decorative container, or third ambient orb appears — verify via DOM/source inspection.

## Slice 3 — Regression, quality, and security

- [x] Frontend production build succeeds — verify via `docker compose build frontend`.
- [x] Running frontend is recreated and healthy — verify via `docker compose up -d --build frontend` and
  `docker compose ps frontend`.
- [x] Changed TS/TSX files pass focused ESLint in the frontend container/build image — verify via scoped container
  ESLint command.
- [x] Repository-wide lint is run and inherited findings are recorded separately — verify via container project
  lint output.
- [x] `/`, `/research`, and `/workspace` show no application-origin browser errors — verify via browser console
  inspection.
- [x] No dependency/lockfile, backend, unsafe HTML, secret, quality-number, or research-content change is present —
  verify via focused manifest/source scans without performing git operations.
- [x] Formal `/code-review` and `/security-review` availability is checked; if unavailable, the gap and focused
  local checks are recorded rather than reported as passed — verify in `testresults.md`.
