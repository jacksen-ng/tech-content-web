# Implementation — Transparent app navbar

- **Proposed branch:** `feature/023-navbar-transparent` (creating it is a git action, approved per-action at Phase 8; may be batched onto the 022 branch if the user prefers — their call at Phase 8)

## Slices

1. **Navbar CSS** (surface: tcw-frontend) — `frontend/app/globals.css` `.app-navbar`:
   set `background: transparent`, delete the `backdrop-filter` line, delete the
   `border-bottom` line. Nothing else.

## Authorized Tier-2 actions

The single CSS edit above; container build + `docker compose up -d --build frontend`
for verification (L-001/L-002); testresults.md updates. No git actions, no deletes.

## Deviation log

(appended during Phase 5 — mechanics-only deviations that keep the approved intent)
