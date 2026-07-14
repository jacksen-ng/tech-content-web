# Implementation — Homepage title-first copy

- **Proposed branch:** `codex/homepage-title-first-copy` — branch creation requires separate approval.

## Slices

1. Remove approved supporting paragraphs and workflow step markup/data from
   `frontend/components/home/HomePage.tsx`.
2. Remove unused workflow-step CSS and tighten affected spacing in `frontend/app/globals.css`.
3. Build and recreate the frontend in Docker, then verify the homepage in the browser.

## Authorized Tier-2 actions

- Edit the two listed frontend files.
- Remove the approved JSX elements, props, data, and now-unused CSS rules.
- Run container build/lint, recreate the frontend container, perform browser checks, and update this
  spec set with `testresults.md`.
- No git action, file deletion, dependency change, backend change, or deployment is authorized.

## Deviation log

None.
