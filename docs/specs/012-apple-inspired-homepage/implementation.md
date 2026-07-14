# Implementation — Apple-inspired homepage

- **Proposed branch:** `codex/apple-inspired-homepage` — branch creation remains a separate git action
  requiring explicit approval.

## Slices
1. **Route and shell separation** — preserve the existing page logic at `/workspace`, render homepage
   chrome only at `/`, and update application links — `frontend/app`, `frontend/components/shell` —
   `tcw-frontend`.
2. **Homepage composition** — add the semantic homepage sections, CSS-built workspace preview, and
   Japanese product copy — `frontend/components/home`, `frontend/app/page.tsx` — `tcw-frontend`.
3. **Visual system and motion** — extend existing Tailwind theme tokens and global utilities for warm
   light surfaces, glass navigation, ambient shadows, responsive narrowing, focus, and reduced-motion
   behavior — `frontend/app/globals.css`, homepage components — `tcw-frontend`.
4. **Navigation polish** — make the application brand return to `/`, point the workspace tab to
   `/workspace`, and preserve active-tab behavior on existing routes — `frontend/components/shell` —
   `tcw-frontend`.
5. **Verification record** — run the Docker build and live-container browser checks defined in
   `testing.md`, then record evidence in `testresults.md` — frontend Docker surface —
   `tcw-frontend`.

## Authorized Tier-2 actions
- Create new homepage and shell components and the `/workspace` route.
- Edit frontend route, layout, navigation, global-style, and homepage component files required by the
  approved slices.
- Reuse existing `lucide-react` and `motion` dependencies; do not change manifests or lockfiles.
- Run read-only inspection commands and Docker build, lint, container recreation, and browser checks.
- Update these spec documents and create `testresults.md` with verification evidence.
- No git action, delete, package install, dependency update, or deployment is authorized.

## Deviation log
- The preferred `/code-review` and `/security-review` gates were unavailable in the current tool
  surface. Focused container lint, source scans, browser behavior checks, and console inspection were
  used and recorded without claiming those formal gates passed.
- Project-wide lint exposed pre-existing effect-state errors inherited by the moved workspace and
  existing components. They remain out of scope; the newly introduced homepage and shell files pass
  focused container lint.
