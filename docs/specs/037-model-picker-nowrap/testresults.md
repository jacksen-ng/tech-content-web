# Test Results — model picker single-line labels

- **Spec:** 037-model-picker-nowrap
- **Run date:** 2026-08-12
- **Result:** all scoped acceptance criteria passed; repository lint baseline remains red

## Per criterion

| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| OpenAI-selected labels stay single-line | Recreated Docker frontend + browser screenshot and DOM geometry at `/workspace` | pass | Both labels computed `white-space: nowrap`; OpenAI label `clientWidth=128`, `scrollWidth=128`, `height=16`; both option rows `height=32`. |
| Claude-selected labels stay single-line | Select Claude, reopen, browser screenshot and DOM geometry | pass | Both labels remained `nowrap`; Claude label `clientWidth=99`, `scrollWidth=99`, `height=16`; both option rows remained `height=32`. |
| Stable columns and right anchor | Compare DOM rectangles in both provider states | pass | Menu remained `202.046875px` wide in both states; both rows remained `192.046875px`; menu and trigger right edges both remained at `399px`. |
| Picker interaction regression | Browser-select both options, reselect active option, click outside, press Escape | pass | Selection closed and updated the trigger; active-option no-op closed; outside click closed; Escape closed and returned focus to the trigger with `aria-expanded=false`. |
| Scope and disabled behavior preserved | Focused source review of `ModelSelector.tsx` | pass | Only menu sizing, option grid, label no-wrap, and persistent check-slot rendering changed; provider values, callback guard, disabled guard/effect, outside-click, Escape, and focus logic are unchanged. |
| Focused ESLint recorded separately | `docker run --rm tcw-frontend-verify:037 npm run lint -- components/workflow/ModelSelector.tsx` | pass with inherited baseline finding | Command ran in Linux and reported the pre-existing line-37 `react-hooks/set-state-in-effect` finding; this task did not add or alter that effect. |
| Repository lint and production build | `docker run --rm tcw-frontend-verify:037 npm run lint`; Docker `builder` target | pass with inherited lint baseline | Production build, TypeScript, and eight static routes passed; repository lint remains at the known baseline of 8 errors and 2 warnings across existing files, including the unchanged selector effect. |
| Running artifact | `docker compose up -d --build frontend`; `docker compose ps`; HTTP request | pass | Backend and frontend containers recreated and running; `GET http://localhost:3000/workspace` returned 200. |
| Focused correctness/security gate | Tool availability scan, source pattern scan, browser console | pass locally; preferred gates unavailable | `/code-review` and `/security-review` are not callable, recorded per L-004. No secret/token/password, storage, network request, or dangerous HTML pattern was present in the component; browser console had no errors. |

## Failures & follow-up

No scoped acceptance failure occurred. The existing ESLint baseline remains residual technical debt and
is not attributed to this layout-only change per L-006. The preferred review and security gates were
unavailable; focused local checks were run, but those gates are not reported as passed per L-004.
