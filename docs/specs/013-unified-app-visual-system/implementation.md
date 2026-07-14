# Implementation — Unified application visual system

- **Proposed branch:** `codex/unified-app-visual-system` — branch creation remains a separate git action
  requiring explicit approval.

## Slices
1. **Application tokens and shell** — extend shared app tokens/utilities, restyle `AppShell`, `Navbar`,
   `NavTab`, and reusable buttons — `frontend/app/globals.css`, `frontend/components/shell`,
   `frontend/components/ui` — `tcw-frontend`.
2. **Workspace frame and intake** — restyle the workspace page frame, `WorkflowPanel`, workflow cards,
   form groups, proposal/results, provider row, and status states without changing callbacks —
   `frontend/app/workspace`, `frontend/components/workflow`, related intent components —
   `tcw-frontend`.
3. **Editor and overlays** — restyle `OutputColumn`, `OutputEditor`, source/comparison surfaces,
   onboarding, and overwrite confirmation while preserving state and behavior —
   `frontend/components/output`, `frontend/components/onboarding`, `frontend/components/ui` —
   `tcw-frontend`.
4. **Library** — restyle the library page, source groups, post cards, skeletons, empty, and error states —
   `frontend/app/library`, `frontend/components/library` — `tcw-frontend`.
5. **Style Guide** — replace repetitive fake pattern cards with the approved preparation state —
   `frontend/app/style-guide`, `frontend/components/style-guide` — `tcw-frontend`.
6. **Slide chrome** — harmonize only the slide route's surrounding toolbar, canvas frame, background,
   and controls — `frontend/app/slide/page.tsx` — `tcw-frontend`.
7. **Verification record** — run Docker build and live-container browser checks from `testing.md`,
   then record evidence in `testresults.md` — `tcw-frontend`.

## Authorized Tier-2 actions
- Edit the listed frontend route, shell, workflow, intent, output, onboarding, library, style-guide,
  slide, button, and global-style files required by the approved visual slices.
- Add small presentation-only components or CSS utilities when they preserve current component
  ownership and behavior.
- Reuse current `lucide-react`, `motion`, and provider icon dependencies without manifest changes.
- Run read-only source inspection, Docker build/lint, container recreation, and browser verification.
- Update this spec set and create `testresults.md` with evidence.
- No git action, delete, package installation, dependency change, backend change, or deployment is
  authorized.

## Deviation log
- Shared settings navigation was completed by routing non-workspace settings actions to
  `/workspace?settings=1`, where the existing onboarding modal opens. This preserves modal ownership
  and avoids duplicating user-profile state in the shared shell.
- Formal `/code-review` and `/security-review` gates were unavailable. Focused local checks were
  recorded without claiming those gates passed.
- Focused lint isolated the known `react-hooks/set-state-in-effect` baseline rule; project-wide lint
  was run separately and confirmed the same inherited five errors and two warnings from spec 012.
