# Fallback — Homepage research navigation

Written before implementation. Every git action or delete in a real rollback still requires its own
explicit approval.

## Blast radius

- A homepage layout regression could hide the workspace entry, place later content inside the first
  viewport, block ordinary scrolling, or reduce navigation readability.
- A shell-routing regression could wrap `/research` in the workspace navbar or remove the application
  shell from `/workspace`, `/library`, `/style-guide`, or `/slide`.
- A stale or malformed preview asset could show an obsolete interface, personal data, poor cropping, or
  a broken image.
- Research-copy drift could overstate observational findings, present likes as quality, or expose
  local-only research artifacts.
- The backend and persisted workspace state are unaffected because the change is frontend-static.

## Detection

- Desktop first-viewport or full-page screenshots differ from `testing.md` expectations.
- Browser DOM shows CTA/preview bounds above the first fold, missing route links, a broken image, or the
  wrong navigation shell.
- Scrolling sticks, skips sections, or content remains invisible under reduced-motion settings.
- Browser console reports route, hydration, image, or client-animation errors.
- Focused scans find prediction/score language, local-study asset imports, personal data, backend changes,
  or dependency changes.
- Docker build, focused lint, or route checks fail.

## Rollback procedure

1. Stop before deployment and record the failing criterion plus browser/build evidence.
2. Revert the failing slice's focused component/CSS edits to the last verified slice boundary; any git
   revert or file deletion waits for separate approval.
3. If the preview is the failure, restore the prior product presentation markup only through an approved
   edit or temporarily omit the image while preserving the workspace CTA; deleting the asset requires
   separate approval.
4. If `/research` or shell routing is the failure, remove its navigation entry from the working
   implementation and restore the previous pathname condition through an approved edit; deleting the new
   route files requires separate approval.
5. Re-run the affected `testing.md` slice, then rerun Docker build/recreate and the four-route browser
   regression before considering deployment.
6. If a deployed revision fails, route traffic to the previous known-good Cloud Run revision only after
   separate deployment approval; no deployment action is included in this task.

## Verified

- [ ] Procedure actually executed or rehearsed at least once.
