# Requirement — Homepage focus entrance and navbar CTA

- **Status:** implemented
- **Spec:** 019-homepage-focus-entrance-navbar-cta

## Problem / why now

The current homepage entrance uses vertical movement and a highlight sweep, but the user wants a
calmer replacement. The public navigation also needs a direct workspace entry in addition to the
research page so visitors can move from understanding the thesis project to trying it immediately.

## In scope

- Replace the current title fade-up and highlight sweep with the selected focus entrance.
- Reveal both title lines through opacity, blur-to-clear, and a subtle scale-to-rest transition,
  without vertical movement.
- Let the two existing ambient orbs fade and expand behind the title.
- Keep a short stagger between the two fixed title lines and stop all motion after entry.
- Add `記事を書き始める` to the shared public navigation as the primary action linking to
  `/workspace`.
- Restyle `研究について` as the quieter secondary navigation link.
- Apply the two-action navigation consistently on `/` and `/research`.
- Preserve reduced-motion and no-JavaScript visible fallbacks.

## Out of scope

- New homepage copy, subtitle, scroll indicator, hero CTA, iconography, or additional ambient shapes.
- Changes to below-fold chapters, workspace behavior, research content, application-shell navigation,
  backend, API, prompts, agents, analyzer, crawler, data, or database.
- Route-transition animation, continuous motion, mobile-specific navigation, analytics, deployment,
  new dependencies, git actions, or file deletion.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** `/` replaces the current rise-and-sweep entrance with a one-shot focus transition:
  navigation fades softly, title lines move from slightly blurred and scaled to crisp resting text,
  and the two existing orbs fade/expand. The exact two-line title and title-only content viewport remain
  unchanged. The shared public navigation uses a right-aligned action group containing a secondary
  `研究について` link and a primary black `記事を書き始める` button to `/workspace`; both are
  present on `/` and `/research`. Reduced motion disables all entrance keyframes and exposes the final
  state immediately.
- **Backend/API:** n/a. No endpoint, schema, SSE, provider, agent, grounding, or quality-number change.
- **Data/DB:** n/a. No schema, GCS, crawler, source, or research-artifact change.
- **Cross-cutting:** No dependency or trust-boundary change. Scope remains the AI-coding thesis product.
  Blast radius is limited to the shared marketing navigation and homepage first-render CSS. Rollout is
  frontend-only through Docker build, container recreation, and browser verification.

## Acceptance criteria

1. Normal-motion homepage entry uses opacity, blur-to-clear, and subtle scale-to-rest for the title,
   with no title translation and no highlight sweep.
2. Both existing orbs fade and expand once; no entrance animation loops or remains active after the
   sequence completes.
3. The exact title remains two complete visual lines at the supported desktop viewport and the product
   chapter remains below the first fold.
4. The shared public navigation presents `研究について` as the secondary action and
   `記事を書き始める` as the primary black action linking to `/workspace`.
5. The two navigation actions render and work on both `/` and `/research`; the research page keeps its
   quiet current-page treatment without competing with the workspace CTA.
6. Reduced-motion users receive the final static state immediately, and raw server HTML does not contain
   hidden inline initial states for critical navigation or title content.
7. No dependency, lockfile, backend, workspace-behavior, or research-content change occurs; Docker build,
   focused lint, repository lint reporting, and browser route checks are recorded.

## Delegated decisions

- Use the user-selected focus entrance rather than vertical fade-up, mask reveal, or word-by-word motion.
- Remove the current second-line highlight sweep.
- Use `研究について` as a lightweight secondary link and `記事を書き始める` as the primary black
  navigation action.
- Reuse the existing CSS animation approach and existing icon dependency.

## Open questions

None.
