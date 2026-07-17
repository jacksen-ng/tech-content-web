# Test Results — Homepage focus entrance and navbar CTA

- **Spec:** 019-homepage-focus-entrance-navbar-cta
- **Run date:** 2026-07-16
- **Result:** implementation, Docker build, focused lint, HTTP routing, SSR fallback, and source-level
  animation checks passed; browser visual/runtime checks and formal review gates were unavailable, while
  the inherited repository lint baseline remains red

## Per criterion

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Shared two-action public navigation | Raw server HTML inspection on `/` and `/research` | pass | Each public navbar contains exactly one `.home-nav-research` link to `/research` and one `.home-nav-action` link to `/workspace`. |
| Public action destinations | Link-target inspection plus HTTP requests | pass | `/`, `/research`, and `/workspace` each returned HTTP 200; the two navbar hrefs target the approved routes. Browser click navigation was unavailable. |
| Research current-page hierarchy | Research server HTML and focused CSS inspection | partial | `/research` renders `.home-nav-research.is-current` with `aria-current="page"`; source keeps the workspace action as the only black primary action. Computed-style and screenshot verification were unavailable. |
| Interaction during entry | Browser focus and link activation | environment gap | The browser-control runtime was not callable in this tool surface, so keyboard focus and activation during the animation were not executed. Semantic links remain ordinary server-rendered anchors. |
| Focus entrance mechanics | Focused CSS scan | partial | `home-title-focus-entrance` uses only opacity, `blur(12px) → blur(0)`, and `scale(0.98) → scale(1)`. The old `home-title-sweep` and title `translateY` keyframes are absent. Early/final computed-style samples were unavailable. |
| Orb entrance and single play | Focused CSS scan | partial | The two existing orb selectors use `home-orb-entrance` with opacity and `scale(0.8) → scale(1)` and no `infinite` value. Browser computed iteration inspection was unavailable. |
| Exact two-line first viewport | Raw HTML and unchanged layout-source inspection | partial | One semantic `h1` retains the two block phrases exactly. Hero height and product placement rules were unchanged from verified spec 018, but a new 1280 × 720 bounds check and screenshot were unavailable. |
| Reduced motion | Focused media-query inspection | pass | `prefers-reduced-motion: reduce` disables navigation, orb, and title animations; title filter and transform resolve to their static state. |
| SSR/no-JavaScript fallback | `curl` server HTML scan | pass | Critical `.home-nav*` and `.home-hero-line*` elements contain no inline hidden opacity, blur, scale, or transform initial state. |
| Production build | `docker compose build frontend` | pass | Next.js compiled, type-checked, generated all eight static routes, and produced the frontend image. |
| Running frontend | `docker compose up -d --build frontend` and `docker compose ps frontend` | pass | The recreated frontend container is running on port 3000. |
| Focused lint | Builder-image ESLint on `MarketingNavigation.tsx`, `HeroEntrance.tsx`, and `HomePage.tsx` | pass | Exit 0 with no output. |
| Repository lint baseline | Builder-image `npm run lint` | residual | Five inherited `react-hooks/set-state-in-effect` errors and two inherited unused-prop warnings remain in untouched files, matching L-006. |
| Browser console | Browser logs on `/`, `/research`, and `/workspace` | environment gap | Browser control was unavailable, so application-origin console inspection was not executed. HTTP route checks passed. |
| Local correctness/security | Focused component/CSS scans and implementation review | pass | No unsafe HTML, dynamic evaluation, storage access, network call, secret, dependency, backend, quality-number, or research-content change was introduced. |
| Formal quality/security gates | Callable-tool availability inspection | unavailable | `/code-review` and `/security-review` are not callable in this tool surface. They are not reported as passed; focused local checks are recorded above per L-004. |

## Failures & follow-up

No implementation or build failure occurred. Browser visual/runtime verification remains open because the
required browser-control interface was unavailable in this turn. The fallback procedure was reviewed but
not executed.
