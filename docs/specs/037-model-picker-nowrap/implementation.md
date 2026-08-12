# Implementation — model picker single-line labels

- **Proposed branch:** `codex/037-model-picker-nowrap`

## Slices

### Slice 1 — Stabilize model-option layout
Touched surface → **tcw-frontend**.
- Edit `frontend/components/workflow/ModelSelector.tsx` only.
- Make the popover content-sized with a compact minimum width.
- Make each option label non-wrapping.
- Render a fixed-size check slot for both options, hiding the check visually when the option is not
  selected while retaining the space.
- Preserve component state, callbacks, focus management, event listeners, ARIA state, and styling not
  required for the layout fix.

## Authorized Tier-2 actions
- Edit the single frontend component described above.
- Update this spec set and create `testresults.md` during verification.
- Run focused and project-wide frontend lint and the production build inside containers.
- Recreate the frontend container and visually verify both provider states.
- Not authorized: dependency installation, deletes, branch creation, commit, push, merge, rebase, reset,
  or any other Git action. Each requires separate explicit approval if later requested.

## Deviation log
None.
