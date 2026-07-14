# Requirement — Apple-inspired homepage

- **Status:** implemented
- **Spec:** 012-apple-inspired-homepage

## Problem / why now
The product currently opens directly into a dense writing workspace. The first screen communicates
controls before it communicates the product's purpose, specialization, or research value, which
makes the demo feel rigid and visually unfinished. The product needs a polished homepage that lets
an advisor or seminar student understand the AI-coding writing focus and enter the guided workflow
with confidence.

## In scope
- Make `/` a new Japanese-language marketing and product-orientation homepage.
- Move the existing guided-writing workspace entry to `/workspace` without changing its behavior.
- Establish a light, Apple-inspired visual system based on generous whitespace, strong typography,
  restrained glass surfaces, soft gradients, and subtle motion.
- Present the product's AI-coding specialization, guided-writing value, two workflows, and research
  rationale without fabricated metrics or reopening the Performance-Prediction decision.
- Give the homepage its own floating navigation while preserving application navigation for the
  workspace, library, style guide, and slide pages.
- Update application navigation links so the brand returns home and the workspace tab points to
  `/workspace`.

## Out of scope
- Backend, API, SSE, agent-loop, prompt, or data-source changes.
- Changes to the guided-writing workflow, onboarding fields, editor behavior, or local-storage data.
- Authentication, pricing, testimonials, analytics, CMS, or additional marketing pages.
- A dark theme, theme toggle, dedicated mobile design, or new visual-asset generation.
- Visible engagement scoring, quality scores, or a decision on Performance-Prediction framing.
- New packages, font packages, remote font dependencies, or adjacent component refactors.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** `/` becomes the homepage and `/workspace` becomes the writing entry. A new homepage
  component owns the hero, value explanation, workflow explanation, research-positioning section,
  final call to action, and footer. The root shell must select the marketing or application chrome by
  pathname. Existing workspace state remains local to the workspace page. Homepage default and hover
  states are required; its content is static, so it has no loading, empty, or recoverable error state.
  All user-facing copy is Japanese. Existing icons come from `lucide-react`, and existing `motion` may
  be used for restrained entrance effects with reduced-motion support.
- **Backend/API:** No endpoint, schema, SSE event, agent-loop, provider, or quality-number change.
  Homepage claims remain qualitative and introduce no analyzer-derived or LLM-invented score.
- **Data/DB:** n/a. No database, GCS, crawler, source-list, or data-layout change.
- **Cross-cutting:** No new dependency. Scope remains AI coding, vibe coding, and harness engineering.
  No new user input, secrets, or PII surface. Rollout is a frontend-only route and presentation change.
  The main blast radius is navigation into the existing workspace and shell sizing on non-home routes.

## Acceptance criteria
1. Visiting `/` shows a polished light homepage that explains the product and provides a primary link
   to `/workspace`.
2. The homepage visually follows the approved Apple-inspired direction while remaining original to
   Tech Content and not copying Theioptera assets or text.
3. The homepage communicates the AI-coding specialization, guided brief-to-draft process, two writing
   paths, and qualitative research rationale in Japanese.
4. Visiting `/workspace` preserves the existing guided-writing, onboarding, streaming, editor, save,
   copy, and regenerate behavior.
5. Application navigation correctly identifies `/workspace`, and the brand provides a route back to
   `/`; existing `/library`, `/style-guide`, and `/slide` pages retain the application shell.
6. The implementation adds no dependency and contains no invented numeric quality claim, emoji, or
   user-visible internal prompt wording.
7. The frontend builds successfully in Docker, the running frontend container is recreated, and the
   homepage and workspace are visually verified in the browser.

## Delegated decisions
- The user delegated the complete visual design after accepting the recommended light Apple-inspired
  direction.
- Use `/` for the homepage and `/workspace` for the existing writing surface because this creates the
  clearest product entry without changing application behavior.
- Use CSS gradients and an interface preview instead of a generated hero image so the result remains
  product-led, fast, and dependency-free.
- Use a desktop-first composition consistent with the locked v1 scope; basic narrowing may remain
  readable, but a dedicated mobile workflow is not added.

## Open questions
None.
