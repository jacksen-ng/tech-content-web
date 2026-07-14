# Implementation — Visual simplification pass

- **Proposed branch:** `codex/visual-simplification-pass` — branch creation remains a separate git
  action requiring explicit approval.

## Slices
1. **Transparent navigation** — simplify homepage navigation and shared application navbar structure,
   active state, and shell spacing — `frontend/components/home`, `frontend/components/shell`,
   `frontend/app/globals.css` — `tcw-frontend`.
2. **Single workspace surface** — move outer frame ownership to the workspace parent and remove child
   panel borders/radii/shadows/gutter while preserving internal layout and scroll —
   `frontend/app/workspace`, `frontend/components/workflow`, `frontend/components/output`, shared CSS —
   `tcw-frontend`.
3. **Homepage copy reduction** — remove approved micro-labels and shorten supporting Japanese copy while
   preserving sections and links — `frontend/components/home/HomePage.tsx` — `tcw-frontend`.
4. **Verification record** — Docker build/recreate, browser visual and interaction checks, focused lint,
   source scans, and `testresults.md` — `tcw-frontend`.

## Authorized Tier-2 actions
- Edit the listed homepage, shell, workspace, workflow, output, and global-style files.
- Remove approved JSX microcopy elements and associated unused style rules; no file deletion is
  authorized.
- Run Docker build/lint, container recreation, browser tests, and read-only source inspection.
- Update this spec set and create `testresults.md`.
- No git action, file deletion, package change, backend change, or deployment is authorized.

## Deviation log
None.
