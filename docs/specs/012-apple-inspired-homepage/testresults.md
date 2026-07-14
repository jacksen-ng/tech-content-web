# Test Results — Apple-inspired homepage

- **Spec:** 012-apple-inspired-homepage
- **Run date:** 2026-07-14
- **Result:** all acceptance criteria passed; project-wide lint retains pre-existing errors

## Per criterion
| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| Homepage shell | Browser DOM and full-page screenshot at `http://localhost:3000/` | pass | Homepage rendered as a 5015px scrolling document with no application header. |
| Workspace route | Browser DOM and viewport screenshot at `/workspace` | pass | Existing workflow selector, model selector, editor, and application navbar rendered. |
| Existing application pages | Browser navigation to `/library`, `/style-guide`, and `/slide` | pass | All routes retained the application navbar; expected page headings rendered where present. |
| Homepage composition | Browser DOM snapshot and full-page screenshot | pass | Hero, product preview, specialization, workflows, research panel, CTA, and footer rendered in Japanese. |
| Homepage actions | Browser click navigation and URL inspection | pass | Primary CTA reached `/workspace`; `仕組みを見る` set `#features` with the target at the viewport top. |
| Content red lines | Focused `rg` scan of homepage source | pass | No fake testimonial, score, percentage, internal action wording, unsafe HTML, external URL, or storage access found. |
| Visual direction | Full-page browser screenshot at 1512 × 862 viewport | pass | Warm-white hierarchy, floating glass nav, soft gradients, product-led preview, and charcoal research panel visible. |
| Keyboard focus | Browser Tab traversal and computed-style inspection | pass | Focused navigation link had a 2px indigo outline with 3px offset. |
| Reduced motion | Focused source inspection | pass | Homepage entrance and interactive transforms are disabled under `prefers-reduced-motion`. |
| Workspace active tab | Browser DOM and class inspection | pass | `/workspace` link was active and pointed to `/workspace`. |
| Brand and existing links | Browser click and href inspection | pass | Brand returned from `/workspace` to `/`; library and style-guide destinations were preserved. |
| Production build | `docker compose build frontend` | pass | Next.js 16.1.3 compiled, type-checked, and prerendered all six application routes. |
| Live container | `docker compose up -d --build frontend` and `docker compose ps frontend backend` | pass | `tcw-frontend` and `tcw-backend` were both running on ports 3000 and 8000. |
| Browser console | Browser log inspection on `/` and `/workspace` | pass | No error-level console entries were reported. |

## Quality-gate notes
- Focused container ESLint for `app/page.tsx`, `components/home/HomePage.tsx`,
  `components/shell/AppShell.tsx`, and `components/shell/Navbar.tsx` passed with no output.
- Project-wide container ESLint reported five existing `react-hooks/set-state-in-effect` errors and
  two existing unused-prop warnings. Two errors moved with the unchanged workspace logic from the old
  root page; the others are in `OnboardingModal`, `OutputEditor`, and `useUserProfile`. They are outside
  this spec and were not silently refactored.
- The preferred `/code-review` and `/security-review` gates are not callable in the current tool
  surface. Focused local checks were run, but the unavailable gates are not reported as passed.

## Failures & follow-up
The first Docker build attempt could not connect because Docker Desktop was not running. Docker
Desktop was started and the exact build was rerun successfully. The project-wide lint baseline remains
a separate residual issue; the spec's new homepage and shell files pass focused lint.
