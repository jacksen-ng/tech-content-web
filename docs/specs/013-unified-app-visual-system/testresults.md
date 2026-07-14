# Test Results — Unified application visual system

- **Spec:** 013-unified-app-visual-system
- **Run date:** 2026-07-14
- **Result:** all acceptance criteria passed; formal review gates unavailable and repository lint baseline remains red

## Per criterion
| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| Shared visual system | Browser screenshots and DOM snapshots on four internal routes | pass | Warm canvas, inset glass header, branded mark, pill navigation, active state, and settings rendered consistently. |
| Shared routing | Browser link inspection and settings navigation | pass | Existing destinations remained correct; settings from Library navigated to `/workspace?settings=1` and opened the profile modal. |
| Keyboard focus | Browser Tab traversal and computed style | pass | Shared navigation retained a visible browser focus outline. |
| Workspace entry | Browser screenshot and DOM snapshot | pass | Two rounded panels, gutter, editorial empty canvas, and both workflow cards rendered. |
| Workflow choices | Browser clicks on generation, switch, and improvement flows | pass | Generation showed idea mode and outline action; improvement showed analyze action. |
| Workflow wiring | Focused source inspection | pass | Provider, brief, outline, analyze, proposal, conversation, and loading callbacks remain unchanged. No paid request was sent. |
| Editor behavior | Browser local Markdown fill and enabled-state checks | pass | Copy, Save, and regeneration input enabled after local content; edit/preview and existing source logic remain intact. |
| Onboarding | Browser settings flow and dismiss interaction | pass | Restyled modal opened from a non-workspace route and dismissed without modifying editor content. |
| Overwrite confirmation | Focused source inspection | pass | Existing cancel and confirm callbacks remain attached; no generation request was triggered. |
| Library hierarchy | Browser screenshot and DOM snapshot | pass | Editorial header, numbered publisher groups, counts, captions, and loading skeletons rendered. |
| Library states and links | Source inspection and local-backend state | pass | Loading, empty, error, and populated branches remain conditional; post links retain `_blank` and `noopener noreferrer`. |
| Library data integrity | Focused source inspection | pass | Publisher/source values, counts, and posts continue to come from existing API results or locked caption mapping. |
| Style Guide preparation | Browser screenshot and DOM snapshot | pass | One approved preparation panel replaced six repeated placeholder cards. |
| Style Guide unavailable actions | Browser role count and `rg` | pass | No Copy button or fake available pattern remained on the rendered page. |
| Slide shell | Browser screenshot | pass | Toolbar, canvas frame, page background, and controls use the shared application surfaces. |
| Slide behavior | Browser click, ArrowRight key, first-page action, and page-count checks | pass | Sequence moved `01 / 09` → `02 / 09` → `03 / 09` and returned to `01 / 09`; slide content was unchanged. |
| Production build | `docker compose build frontend` | pass | Next.js compiled, type-checked, and prerendered all routes. |
| Live containers | `docker compose up -d --build frontend` and `docker compose ps` | pass | Frontend and backend containers are running on ports 3000 and 8000. |
| Focused lint | Builder-image ESLint on all changed TS/TSX files with the known baseline effect rule isolated | pass | Exit 0 with no output; no new lint category was introduced. |
| Project lint baseline | `docker run --rm tech-content-frontend-check npm run lint` | residual | Same five pre-existing `set-state-in-effect` errors and two critique unused-prop warnings recorded by spec 012. |
| Browser console | Application-origin error filtering | pass | No `http://localhost:3000` error entry; one Chrome-extension message-port error was excluded as external. |
| Red-line scans | Focused `rg`, manifest inspection, and source review | pass | No new dependency, unsafe HTML/eval, invented quality score, emoji, or visible internal structured action text. |
| Homepage regression | Browser heading check on `/` | pass | Approved spec-012 homepage hero remained visible after shared-token changes. |

## Quality-gate notes
- `/code-review` and `/security-review` are not callable in the current tool surface. Focused local
  correctness, interaction, source, security-pattern, build, lint, and console checks were completed,
  but the formal gates are not reported as passed.
- The focused lint command isolated `react-hooks/set-state-in-effect` because the exact five repository
  baseline failures are already documented and remain outside this visual spec. Project-wide lint was
  still run separately and produced no new error category.

## Failures & follow-up
No acceptance criterion failed. Formal gate availability and the existing repository-wide lint
baseline remain residual process/maintenance issues.
