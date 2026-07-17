# Test Results — Homepage research navigation

- **Spec:** 017-homepage-research-navigation
- **Run date:** 2026-07-16
- **Result:** functional acceptance passed; reduced-motion runtime emulation and formal review gates were
  unavailable, and the inherited repository lint baseline remains red

## Per criterion

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Single-action public navigation | Browser DOM, keyboard focus, and link navigation | pass | `/` exposes the brand and only `研究について`; both links show a 2px visible focus outline and the research action opens `/research`. |
| Public/application shell routing | Browser route inspection | pass | `/research` has `.home-nav` and no `.app-navbar`; `/workspace`, `/library`, `/style-guide`, and `/slide` each retain `.app-navbar`. |
| Title-only first viewport | DOM bounding boxes and viewport screenshot | pass | At 1280 × 720, hero bounds are `0–720px` and the product chapter starts at `752px`; the first viewport contains only the approved title below the navbar. Evidence: `home-first-viewport.png`. |
| Homepage chapter order and reveal | Manual browser scroll, DOM headings, and source scan | pass | Product, specialization, workflow, research, and final action render in order; normal scrolling works and no `scroll-snap` rule exists. Evidence: `home-product-chapter.png`. |
| Reduced-motion runtime | Source inspection | environment gap | `ScrollReveal` uses `useReducedMotion`, disables initial hiding, and omits `whileInView` animation when reduced motion is active. The Browser surface does not expose media-preference emulation, so the approved runtime emulation step was not executed. |
| Real workspace preview | Live `/workspace` interaction, captured asset, and browser image inspection | pass | Synthetic Codex content produced real brief suggestions; a synthetic Markdown article was previewed in the real right panel. The PNG is 1280 × 720, loads at its natural ratio, and has Japanese alt text. |
| Obsolete preview removal | Focused `rg` scan | pass | No `WorkspacePreview`, `PreviewField`, `home-preview-*`, `home-editor-*`, `home-article-*`, or old product-toolbar selectors remain. |
| Research content structure | Browser DOM and heading inspection | pass | Eight requested research sections, the closing Workspace action, and twelve public reference links render on `/research`. Evidence: `research-hero.png`. |
| Research claim traceability | Side-by-side source scan | pass | Sample size, nine-tag scope, `ΔR² = 0.071`, and follower-reach interpretation match `docs/research/related-work.md` and the completed results report. |
| Research red lines | Browser text and focused source/asset scan | pass | The page distinguishes likes from quality and association from causality; no forbidden score/prediction phrase, raw data path, study code import, or generated study figure appears. |
| Production build | `docker compose build frontend` and final `docker compose up -d --build frontend` | pass | Next.js compiled, type-checked, and prerendered `/research`; the final image includes the corrected PNG asset. |
| Running containers | `docker compose ps frontend backend` | pass | Frontend is running on port 3000 and backend on port 8000 after recreation. |
| Focused lint | Builder-image ESLint on six changed TS/TSX files | pass | Exit 0 with no output. |
| Repository lint baseline | Builder-image `npm run lint` | residual | Five inherited `react-hooks/set-state-in-effect` errors and two inherited unused-prop warnings remain in untouched files, matching L-006's recorded baseline. |
| Browser console | Error-level logs after public and application route checks | pass | No application-origin error entries. |
| Local correctness/security checks | Focused source scans and manual review | pass | No unsafe HTML, secret, storage, network call, dependency edit, personal data, or backend edit was introduced; external references use `rel="noreferrer"`. |
| Formal review gates | Callable-tool availability inspection | unavailable | `/code-review` and `/security-review` are not callable in this tool surface. They are not reported as passed; focused local checks are recorded above per L-004. |

## Failure and correction trail

1. The first 1280px screenshot split `読まれる` across two visual lines.
2. The second title phrase was changed to a block-level span.
3. Docker build/recreate and browser screenshot were rerun; the title now renders as two intentional,
   complete lines.

No circuit breaker was reached. The fallback procedure was reviewed but not executed.
