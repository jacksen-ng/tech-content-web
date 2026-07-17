# Testing — Transparent app navbar

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Navbar CSS

- [ ] Container build passes — `docker compose build frontend` (L-001: never host npm).
- [ ] Visual check on all three pages — `docker compose up -d --build frontend` then hard-refresh (L-002); /workspace, /library, /style-guide each show the navbar with no background panel, no blur, no bottom line.
- [ ] Legibility + function — tabs readable over the gradient, active state visible, brand link and 設定 button work.
- [ ] No layout shift — header row still 64px; content below does not jump (compare before/after screenshot or eyeball the panel top edge).
- [ ] `git status` lists the modified file(s) (L-005).
