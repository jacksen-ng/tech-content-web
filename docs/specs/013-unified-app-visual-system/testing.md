# Testing — Unified application visual system

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Application tokens and shell
- [x] All internal routes render the warm app canvas, inset shared header, homepage brand mark, pill
  navigation, active route, and settings action — verify via browser screenshots and DOM/class checks
  on `/workspace`, `/library`, `/style-guide`, and `/slide`.
- [x] Brand and all three navigation destinations retain correct routing — verify via browser clicks
  and URL inspection.
- [x] Keyboard focus is visible on shared navigation and settings — verify by browser Tab traversal and
  computed-style inspection.

## Slice 2 — Workspace frame and intake
- [x] Workspace entry renders two rounded panels with a gutter and both existing workflow choices —
  verify via browser screenshot and DOM snapshot.
- [x] Selecting each workflow still reveals its existing controls and copy — verify through browser
  clicks and visible-control checks.
- [x] Provider, brief suggestion, outline, analysis, proposal, conversation, and loading presentation
  remain wired to their existing callbacks — verify via focused source inspection and reachable UI
  states without sending paid LLM requests.

## Slice 3 — Editor and overlays
- [x] Edit/Preview tabs, direct Markdown editing, Copy, Save, regeneration input, comparison, streaming,
  and empty states retain their enabled/disabled logic — verify via browser interaction with local
  editor content and focused source inspection.
- [x] Settings opens the restyled onboarding modal, existing values/options remain present, and dismiss
  does not alter workspace content — verify via browser interaction without saving a new profile.
- [x] Overwrite confirmation retains cancel and confirm callbacks — verify via focused source inspection;
  no paid generation request is triggered solely for visual testing.

## Slice 4 — Library
- [x] Library header and publisher groups render the approved hierarchy — verify via browser screenshot
  and DOM snapshot.
- [x] Loading, empty, error, and populated branches remain data-driven and external article links retain
  safe target/rel attributes — verify via source inspection plus the state served by the local backend.
- [x] No source, count, article, or publisher is invented by the presentation layer — verify with focused
  source inspection.

## Slice 5 — Style Guide
- [x] Style Guide renders one approved preparation panel instead of six fake working pattern cards —
  verify via browser screenshot and DOM snapshot.
- [x] The page shows no fake Copy action or unavailable pattern content — verify with focused `rg` and
  browser DOM checks.

## Slice 6 — Slide chrome
- [x] Slide outer toolbar, canvas frame, background, and controls match the app visual system — verify
  via browser screenshot.
- [x] Slide title/content, `01 / 09` sequence, first/previous/next controls, and Arrow key navigation are
  unchanged — verify through browser clicks, keyboard actions, and visible page-count checks.

## Slice 7 — Build and quality
- [x] Frontend production build succeeds in Linux — verify via `docker compose build frontend`.
- [x] Running frontend is recreated — verify via `docker compose up -d --build frontend` and
  `docker compose ps frontend backend`.
- [x] New and changed files pass focused ESLint inside the builder container — verify with a targeted
  container ESLint command; run project-wide lint separately and distinguish inherited findings per
  L-006.
- [x] No browser console error attributable to this redesign appears on affected routes — verify via
  browser console-log inspection.
- [x] Focused source scans find no new dependency, unsafe HTML/eval, fabricated quality number, emoji,
  or visible internal structured action wording — verify via manifest inspection and `rg`.
