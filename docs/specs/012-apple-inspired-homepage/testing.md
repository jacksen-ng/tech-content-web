# Testing — Apple-inspired homepage

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Route and shell separation
- [x] `/` renders the homepage without the fixed-height application shell — verify via browser DOM and
  screenshot after recreating the frontend container.
- [x] `/workspace` renders the existing two-column guided-writing UI — verify via browser screenshot
  and visible workflow selector after recreating the frontend container.
- [x] `/library`, `/style-guide`, and `/slide` still render inside the application shell — verify via
  browser navigation and visible application navbar.

## Slice 2 — Homepage composition
- [x] Hero, specialization, workflow, research rationale, final CTA, and footer render with the approved
  Japanese copy — verify via browser DOM snapshot and full-page screenshot.
- [x] All homepage primary actions navigate to `/workspace`, and anchor navigation reaches the correct
  section — verify through browser clicks and URL/viewport checks.
- [x] Homepage source contains no testimonial, fake customer, fabricated score, percentage, or visible
  internal-prompt wording — verify with focused `rg` checks in the changed frontend files.

## Slice 3 — Visual system and motion
- [x] Homepage uses the approved warm-white palette, floating glass navigation, large display hierarchy,
  product preview, and controlled dark contrast panel — verify via full-page browser screenshot at the
  default desktop viewport.
- [x] Keyboard focus remains visible on navigation and CTA links — verify by browser keyboard traversal
  and screenshot or DOM state inspection.
- [x] Reduced-motion CSS covers homepage entrance and hover motion — verify with focused source inspection
  and the Docker build output.

## Slice 4 — Navigation polish
- [x] Application `ワークスペース` tab links to and is active on `/workspace` — verify via browser DOM
  and click navigation.
- [x] Application brand links back to `/`, while library and style-guide links retain their destinations —
  verify via browser clicks and URL inspection.

## Slice 5 — Build and live verification
- [x] Frontend production build succeeds in the Linux container — verify via
  `docker compose build frontend`.
- [x] The running frontend is recreated from the new image — verify via
  `docker compose up -d --build frontend` followed by container status inspection.
- [x] No browser console errors attributable to the new homepage or route split appear on `/` or
  `/workspace` — verify via browser console-log inspection after navigation.
