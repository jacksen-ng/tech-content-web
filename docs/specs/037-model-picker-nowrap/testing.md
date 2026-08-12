# Testing — model picker single-line labels

Phase 6 runs this file top to bottom. Frontend lint and build run in containers per L-001, and both the
changed-file and repository-wide lint results are recorded separately per L-006.

## Slice 1 — Stabilize model-option layout
- [x] Open the picker with OpenAI selected and confirm both model names render on one line — verify in
  the recreated frontend container at the supported desktop viewport with a screenshot or DOM geometry.
- [x] Switch to Claude, reopen the picker, and confirm both model names remain on one line — verify in
  the same browser scenario with a screenshot or DOM geometry.
- [x] Confirm option icon, label, and check columns retain the same alignment and the popover stays
  right-anchored above the trigger — compare both visual states.
- [x] Confirm selecting either provider closes the menu and updates the trigger; outside-click and Escape
  still close it — exercise the existing interactions in the browser.
- [x] Confirm the implementation changes only layout classes/check-slot rendering and does not change
  model values, callbacks, focus handling, or disabled behavior — focused source review.
- [x] Run ESLint for `components/workflow/ModelSelector.tsx` inside the frontend container and record the
  result separately from the repository baseline.
- [x] Run repository-wide frontend lint and the production build inside containers, then recreate the
  frontend service before visual verification.
- [x] Run focused correctness and security review; if the preferred gates are unavailable, record that
  gap and the focused local checks rather than claiming the gates passed, per L-004.
