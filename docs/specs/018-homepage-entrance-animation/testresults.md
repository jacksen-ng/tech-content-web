# Test Results — Homepage entrance animation

- **Spec:** 018-homepage-entrance-animation
- **Run date:** 2026-07-16
- **Result:** functional acceptance passed; reduced-motion runtime emulation and formal review gates were
  unavailable, and the inherited repository lint baseline remains red

## Per criterion

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Layered normal-motion entrance | Browser reload, computed-style samples, and authored timing inspection | pass | Initial samples showed navigation at `opacity: 0; translateY(-10px)`, both orbs at `opacity: 0; scale(0.88)`, and both title lines at `opacity: 0; translateY(24px)`. Final samples settled at full opacity and resting transforms. The latest authored finish is the right orb at `0.16s + 0.72s = 0.88s`. |
| One-time highlight and no loops | Browser computed styles and focused CSS scan | pass | The accent line runs `home-title-sweep` once for `0.5s` after a `0.38s` delay; all entrance and sweep iteration counts are `1`, with no `infinite` rule. |
| Exact semantic title | Browser DOM, bounding boxes, and screenshot | pass | One `h1` contains the exact two approved phrases as two block lines. At 1280 × 720, line one occupies `305–384px` and line two `384–463px`. Evidence: `home-entrance-final.png`. |
| Title-only first viewport | Browser bounding boxes and screenshot | pass | At 1280 × 720, the product chapter starts at `752px`; no CTA, label, supporting copy, or product content crosses the first fold. |
| Reduced-motion behavior | CSS and component source inspection | environment gap | The focused media query sets navigation, both orbs, and both title-line animations to `none`, leaving their default visible/static values. The Browser surface exposes viewport but not media-preference emulation, so runtime reduced-motion emulation was unavailable. |
| No-JavaScript semantic fallback | Server HTML inspection with `curl` | pass | The server response contains the navigation, both title phrases, and both orbs without serialized inline `opacity: 0` or transforms; CSS can complete independently of hydration. |
| Navigation interaction and research-page isolation | Immediate homepage link activation and browser route inspection | pass | The single homepage research link was enabled during entry and opened `/research`; the research page navigation reports `animation-name: none`, full opacity, and no transform. |
| Existing below-fold reveal | Manual scroll and computed-style inspection | pass | At `scrollY: 620`, the product chapter settled at `opacity: 1; transform: none`; normal scroll remains enabled and `scroll-snap-type` is `none`. |
| Homepage content subtraction | DOM and source inspection | pass | The opening adds no label, icon, CTA, container, or third orb; the title remains the only hero content. |
| Production build | `docker compose build frontend` and final `docker compose up -d --build frontend` | pass | Next.js compiled, type-checked, and prerendered all routes; the final frontend container was recreated and is running on port 3000. |
| Focused lint | Builder-image ESLint on three changed TS/TSX files | pass | Exit 0 with no output. |
| Repository lint baseline | Builder-image `npm run lint` | residual | Five inherited `react-hooks/set-state-in-effect` errors and two inherited unused-prop warnings remain in untouched files, matching L-006's recorded baseline. |
| Browser console and route regression | Browser logs on `/`, `/research`, and `/workspace` | pass | All three routes loaded expected content with no application-origin warning or error entries. |
| Local correctness/security checks | Focused source scans and manual review | pass | No unsafe HTML, dynamic evaluation, network call, secret, storage access, dependency edit, backend edit, quality number, or research-content change was introduced. |
| Formal review gates | Callable-tool availability inspection | unavailable | `/code-review` and `/security-review` are not callable in this tool surface. They are not reported as passed; focused local checks are recorded above per L-004. |

## Failures & follow-up

1. The first implementation used Motion initial values for navigation, orbs, and title lines.
2. Server HTML inspection found that these hidden values were serialized into the response, which could leave
   critical content invisible if JavaScript failed to hydrate.
3. The entrance was changed to equivalent one-shot CSS keyframes with a CSS reduced-motion override.
4. Docker build, focused lint, server HTML inspection, browser timing samples, screenshot, navigation, scroll, and
   route regressions were rerun and passed.

No circuit breaker was reached. The fallback procedure was reviewed but not executed.
