# Implementation — Homepage research navigation

- **Proposed branch:** `codex/homepage-research-navigation` — creating it remains a separate git action
  requiring explicit approval.

## Slices

1. **Shared public navigation and shell routing** → extract the homepage navigation into a focused shared
   marketing component, replace its links with the approved research action, and make `/research` bypass
   the application shell → `frontend/components/home`, `frontend/components/shell/AppShell.tsx`,
   `frontend/app/globals.css` → `tcw-frontend`.
2. **Title-only homepage and scroll chapters** → split the current hero into title and product chapters,
   remove the hand-built preview markup, retain existing downstream content, and add reduced-motion-aware
   enter-viewport reveals without a new dependency → `frontend/components/home/HomePage.tsx`, focused
   home components if needed, `frontend/app/globals.css` → `tcw-frontend`.
3. **Real workspace preview asset** → use the running `/workspace` new-article flow with synthetic content,
   capture the approved brief-suggestion state, add the optimized static preview under `frontend/public/`,
   and render it in the product chapter → `frontend/public/images/`, homepage component → `tcw-frontend`.
4. **Long-form research page** → add `/research`, curate Japanese public-facing content from the current
   repository research documents, preserve associational language and citations, and add a workspace
   closing action → `frontend/app/research`, `frontend/components/research`, optional focused frontend
   content module, `frontend/app/globals.css` → `tcw-frontend`.
5. **Verification record** → execute `testing.md` in Docker/browser order and write evidence to
   `testresults.md`; run focused local quality/security checks and record unavailable formal gates →
   spec docs → `harness-engineering`, `tcw-frontend`.

## Authorized Tier-2 actions

- Create and edit the listed frontend components, route, focused content module, CSS, static screenshot
  asset, and this spec set.
- Capture and optimize a screenshot of the local running application using synthetic demo content.
- Run Docker-based build and lint, recreate the frontend container, and perform browser checks.
- Use existing dependencies only; no manifest or lockfile change is authorized.
- No backend edit, local-study data/code/figure import, deployment, git action, file deletion, or overwrite
  of user research documents is authorized.

## Deviation log

None.
