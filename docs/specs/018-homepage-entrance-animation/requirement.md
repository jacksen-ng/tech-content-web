# Requirement — Homepage entrance animation

- **Status:** implemented
- **Spec:** 018-homepage-entrance-animation

## Problem / why now

The title-only homepage opening created by spec 017 establishes a clear message, but its first render is
entirely static. The user selected a restrained layered entrance so the first visit feels intentional
without delaying comprehension, competing with the thesis message, or turning the page into a decorative
portfolio experience.

## In scope

- Add a single-play entrance sequence to the fixed marketing navigation, the two-line homepage title, and
  the two existing ambient light orbs.
- Reveal the two title lines with a short staggered fade-and-rise motion while preserving their intentional
  semantic line break.
- Add one restrained light sweep to the gradient second line after it becomes visible.
- Keep the complete entrance sequence at approximately 0.9 seconds and render the final state persistently.
- Respect the operating-system reduced-motion preference by rendering the final static state immediately.
- Verify the animation and final layout at the supported desktop viewport using the running Docker frontend.

## Out of scope

- New homepage copy, labels, icons, calls to action, decorative containers, or continuously looping motion.
- Changes to below-fold chapter reveals, `/research`, `/workspace`, the application shell, or navigation
  destinations.
- Backend, API, SSE, provider, agent-loop, prompt, analyzer, crawler, data, or database changes.
- Mobile-specific choreography, route-transition animation, persistence across routes, or animation analytics.
- New or updated dependencies, deployment, git actions, file deletion, or replacement of the workspace image.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** The animation lives only on `/` at initial render. Focused CSS keyframes preserve semantic
  server-rendered content and use `prefers-reduced-motion` for the static fallback. Navigation enters with a small opacity/down-to-rest
  transition; the existing two title phrases enter as separate masked lines with a short stagger; both existing
  orbs fade and scale to rest; the gradient second line receives one short non-looping highlight sweep. The title
  remains readable in its final state, retains its exact Japanese copy and two-line desktop layout, and has no
  loading, empty, or error state. The existing `ScrollReveal` behavior below the fold remains unchanged.
- **Backend/API:** n/a. No endpoint, schema, SSE, provider, agent, grounding, or quality-number surface changes.
- **Data/DB:** n/a. No schema, GCS, crawler, locked-source, or research-artifact change.
- **Cross-cutting:** No dependency or trust-boundary change. Scope remains the AI-coding thesis product. No
  logging or production metric is needed for a deterministic presentational effect. The blast radius is the
  homepage first render, hydration, fixed navigation positioning, title wrapping, reduced-motion handling, and
  animation performance. Rollout is frontend-only through the existing Docker build and container recreation.

## Acceptance criteria

1. On a normal-motion initial visit to `/`, the fixed navigation, two existing orbs, and both title lines enter
   in a restrained layered sequence and reach their stable final state within approximately 0.9 seconds.
2. The second title line receives at most one subtle highlight sweep; no homepage entrance effect loops or keeps
   moving after the sequence completes.
3. The exact title remains `AI コーディングの経験を、` on the first visual line and
   `読まれる技術記事へ。` on the second at the supported desktop viewport before, during, and after entry.
4. The first content viewport still contains only the approved title, with no CTA, supporting copy, label, or
   below-fold product content crossing the fold after the animation settles.
5. With reduced motion enabled, the navigation, title, and orbs render immediately in their final static state,
   without translation, scaling, masking, or sweep animation.
6. Below-fold `ScrollReveal` chapters, navigation links, focus states, `/research`, and `/workspace` behavior are
   unchanged.
7. No package, lockfile, backend, or research-content change occurs; Docker production build, focused lint,
   repository-wide lint reporting, and browser checks are completed and recorded.

## Delegated decisions

- Use the user-selected lightweight layered entrance: navigation fade, staggered title reveal, ambient-orb
  appearance, and one restrained highlight sweep.
- Play the sequence once per homepage mount rather than persisting a cross-session "already viewed" flag.
- Keep the complete sequence around 0.9 seconds and favor immediate readability over theatrical motion.
- Use existing frontend capabilities without introducing another animation dependency.

## Open questions

None.
