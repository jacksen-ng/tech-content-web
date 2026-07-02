# Requirement — research slide page

- **Status:** implemented
- **Spec:** 007-research-slide-page

## Problem / why now
The author needs to present the research direction to a professor tomorrow. The deployed app already demonstrates the proposed writing-support system, but there is no concise, presentation-ready route that explains the research background, purpose, analysis plan, expected contribution, and how the app fits the research. The page should be available at `/slide` so it can be opened directly from the deployed frontend URL.

## In scope
- Add a presentation route at `/slide`.
- Present the user's supplied research background, purpose, expected contribution, proposal, target users, and system overview in Japanese.
- Use a research-demo visual style that matches the existing app: quiet, readable, focused, and presentation-ready.
- Include slide navigation with keyboard support for left/right arrows.
- Include a visual summary of the app workflow: brief suggestions, outline confirmation, Markdown draft generation, and editor refinement.
- Avoid invented quantitative findings or engagement scores.

## Out of scope
- Backend changes.
- Fetching live research data.
- Importing from the sibling `tech-content-analysis` repository.
- Implementing statistical analysis, charts with real coefficients, or regression results.
- Adding packages.
- Changing the main workspace workflow.
- Git, deploy, or Cloud Run actions. Those require separate approvals.

## Impact map
- **Frontend/UX:** Add a new static presentation page under `frontend/app/slide/page.tsx`. The page uses the existing app layout and Tailwind theme, but the content area behaves like a 16:9 slide deck with previous/next navigation and progress. No new nav item is required; the direct `/slide` link is enough for the presentation.
- **Backend/API:** n/a. No API contract, SSE, provider, prompt, or agent change.
- **Data/DB:** n/a. No crawler, GCS, DB, or Qiita data artifact change. The slide describes the research plan without committing local raw data or derived files.
- **Cross-cutting:** No dependency changes. The domain stays within AI coding / Vibe Coding technical articles. The quality-number red line holds: the slide may mention planned variables such as likes count, followers, headings, code blocks, and images, but must not invent analysis results, scores, coefficients, or predicted engagement numbers.

## Acceptance criteria
1. `/slide` renders a Japanese research presentation page with 9 concise slides.
2. The deck covers background, problem, purpose, analysis design, expected contribution, proposed system, system overview, app workflow, and closing significance.
3. The slide page supports next/previous controls and left/right keyboard navigation.
4. The page visually matches the existing app style and remains readable in a browser presentation.
5. The page contains no fabricated quantitative results, coefficients, scores, or predicted likes.
6. No backend, dependency, or deployment workflow file is changed.

## Delegated decisions
- User accepted the recommended direction: a research-presentation page that connects the study to the app.
- The slide deck will be static and local to the frontend.
- The direct URL `/slide` is sufficient; no navbar tab is required.

## Open questions
None.
