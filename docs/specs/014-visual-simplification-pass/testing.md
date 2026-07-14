# Testing — Visual simplification pass

## Slice 1 — Transparent navigation
- [x] Homepage navbar spans the top edge with no floating outer capsule, inset margin, large radius, or
  card shadow — verify via desktop browser screenshot and computed-style inspection.
- [x] Application navbar uses the same integrated transparent treatment and a restrained active route —
  verify via screenshots on `/workspace`, `/library`, and `/style-guide`.
- [x] Homepage anchors, workspace CTA, app routes, brand, settings, and visible keyboard focus remain
  functional — verify via browser clicks, URL inspection, and Tab traversal.

## Slice 2 — Single workspace surface
- [x] Workspace has one outer radius/border/shadow and one internal vertical divider with no column gap —
  verify via screenshot and computed bounding/style inspection.
- [x] Both workflow choices and active workflow controls remain reachable — verify via browser clicks.
- [x] Local Markdown editing still enables Copy, Save, and regeneration input; panel scrolling and empty
  editor state remain usable — verify via browser interaction without paid generation.

## Slice 3 — Homepage copy reduction
- [x] Approved English eyebrows, numeric micro-labels, workflow English labels, scroll note, and redundant
  footer microcopy are absent — verify via browser DOM and focused `rg`.
- [x] Required homepage sections, Japanese headings, CTAs, research items, workflow steps, and route links
  remain — verify via browser DOM snapshot and link inspection.
- [x] Full-page composition retains appropriate whitespace after removals — verify via full-page desktop
  screenshot.

## Slice 4 — Build and quality
- [x] Frontend production build succeeds in Linux — verify via `docker compose build frontend`.
- [x] Running frontend is recreated — verify via `docker compose up -d --build frontend` and container
  status inspection.
- [x] Changed files pass focused container ESLint, with repository-wide baseline run separately per
  L-006 — verify with builder-image lint commands.
- [x] No application-origin browser console errors or new dependency/unsafe HTML/fabricated score/internal
  action wording appears — verify via console filtering, manifest inspection, and focused `rg`.
