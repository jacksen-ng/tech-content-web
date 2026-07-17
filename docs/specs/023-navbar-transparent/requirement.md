# Requirement — Transparent app navbar

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 023-navbar-transparent

## Problem / why now

The app navbar (`.app-navbar`, shown on /workspace, /library, /style-guide) renders as
a 70%-opaque off-white bar with `backdrop-filter: blur(20px)` and a bottom hairline —
visually heavier than the redesigned homepage. The user wants it transparent.
Grounding: `.app-shell` is a `100vh` / `overflow: hidden` column layout, so page
content scrolls inside `.app-content` and NEVER passes beneath the navbar — the blur
currently has nothing to blur, and full transparency carries no legibility risk and
needs no scroll-aware machinery.

## In scope

- `.app-navbar` in `frontend/app/globals.css`: `background: transparent`, remove
  `backdrop-filter`, remove `border-bottom` (decided by user: fully transparent, no
  hairline).

## Out of scope

- Homepage `/` and `/research` (they don't render this Navbar).
- Navbar structure, tabs, settings button, copy, behavior — unchanged.
- Any other surface polish.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** one CSS class in `globals.css`; nav text/tab colors unchanged and
  remain legible over the shell's light gradient background. Tailwind preflight uses
  `box-sizing: border-box`, so removing the 1px border does not shift the fixed 64px
  height.
- **Backend/API:** n/a.
- **Data/DB:** n/a.
- **Cross-cutting:** no dependencies, no secrets, blast radius = cosmetic only on the
  three shell pages.

## Acceptance criteria

1. On /workspace, /library, /style-guide the navbar shows no background panel, no blur,
   no bottom line — it blends into the page background.
2. Tabs, active-tab state, brand link, and settings button remain legible and
   functional on all three pages.
3. Frontend container build passes; no layout shift in the 64px header row.

## Delegated decisions

(none — the one Tier-1 choice, "fully transparent + drop hairline", was made
explicitly by the user 2026-07-17)

## Open questions

(none)
