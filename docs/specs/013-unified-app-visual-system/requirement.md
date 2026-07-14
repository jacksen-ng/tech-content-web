# Requirement — Unified application visual system

- **Status:** implemented
- **Spec:** 013-unified-app-visual-system

## Problem / why now
Spec 012 established a polished warm-white, product-led homepage, but the internal application still
uses the previous flat white shell, thin dividers, small square controls, and repetitive placeholder
cards. Moving from the homepage into the workspace, library, style guide, or presentation surface now
feels like switching to a different product. The internal pages need one coherent visual system while
preserving their existing behavior and specialized layouts.

## In scope
- Extend the homepage's warm-white, charcoal, soft-indigo, translucent-surface design language to the
  shared application shell and internal pages.
- Redesign the shared navbar with the homepage brand mark, pill-like active navigation, a quieter
  settings action, and an integrated warm translucent surface.
- Redesign `/workspace` presentation: page frame, workflow intake panel, workflow choices, form fields,
  status/proposal surfaces, provider control, output editor toolbar, actions, empty state, comparison,
  and editor canvas.
- Redesign `/library` page hierarchy, publisher columns, article cards, loading skeletons, empty states,
  and error states without changing its API calls or source list.
- Replace the six repetitive placeholder cards on `/style-guide` with an honest, polished preparation
  state that explains the future value without presenting unavailable patterns as working content.
- Restyle onboarding, overwrite confirmation, and reusable button surfaces so application overlays do
  not revert to the old visual language.
- Harmonize `/slide` outer chrome, background, canvas frame, and navigation controls while preserving
  every existing slide's content, order, interaction, and internal presentation layout.

## Out of scope
- Homepage redesign beyond shared token adjustments required for consistency.
- Backend, API, SSE, provider, storage, workflow state, prompt, or article-generation changes.
- New library filters, search, saved items, style-guide content, copy-to-clipboard behavior, or CMS.
- Rewriting slide research claims, adding slide content, or redesigning each slide's internal layout.
- Mobile-specific application layouts, dark mode, theme switching, authentication, or new routes.
- New packages, remote fonts, generated image assets, quality scores, or engagement-scoring surfaces.
- Refactoring the existing effect-state lint findings from spec 012.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** The application shell and all visible core-page surfaces receive shared app tokens,
  spacing, radii, shadows, and focus behavior derived from the homepage. Existing components are
  restyled in place to preserve architecture. Workspace state remains owned by the current page and
  hooks; library data remains owned by existing API hooks. Default, loading, empty, error, streaming,
  disabled, active, hover, focus, modal, and comparison states are explicitly covered. User-facing copy
  stays Japanese. `/slide` receives only outer-chrome harmonization.
- **Backend/API:** No endpoint, schema, SSE event, provider, tool-gating, agent-loop, or quality-number
  change. Library request behavior and workspace request payloads remain identical.
- **Data/DB:** n/a. No database, GCS, crawler, source list, or stored-profile format change.
- **Cross-cutting:** No dependency change. Scope remains within AI coding, vibe coding, and harness
  engineering. No new input trust boundary, secret, or PII surface. The main blast radius is global
  CSS and shared UI components affecting every internal route; the fallback isolates those shared
  surfaces and restores the spec-012 application presentation if required.

## Acceptance criteria
1. `/workspace`, `/library`, and `/style-guide` visibly share the homepage's warm-white, charcoal,
   soft-indigo, rounded, low-shadow visual language while retaining distinct page purposes.
2. Shared navigation feels continuous with the homepage, correctly marks active routes, returns to
   `/`, opens settings, and retains the same three application destinations.
3. Every existing workspace workflow action and state remains available: workflow choice, brief input,
   suggestions, outline/analyze actions, proposals, streaming status, editor tabs, copy, save,
   regeneration, comparison, provider display, onboarding, and overwrite confirmation.
4. Library loading, populated, empty, and error states remain data-driven and visually coherent; no
   source, count, external link, or API behavior is fabricated or removed.
5. Style Guide no longer renders six fake working cards; it presents a clear preparation state and a
   useful explanation without implying unavailable copy actions.
6. Slide content, sequence, keyboard controls, and next/previous behavior remain unchanged while its
   surrounding chrome visually belongs to the application.
7. No package, API contract, storage key, fabricated quality number, internal-prompt bubble, emoji, or
   off-domain content is introduced.
8. Docker production build succeeds, the frontend container is recreated, all affected routes and
   relevant states are visually checked, and new/changed files pass focused container lint.

## Delegated decisions
- The user selected option 1: fully unify the core product and harmonize only the Slide outer shell.
- Preserve the existing desktop-first, two-column workspace architecture and improve its hierarchy
  rather than replacing it with a new interaction model.
- Replace the misleading repetitive Style Guide placeholders with one honest preparation experience;
  actual pattern content remains a future task.
- Reuse existing icons and dependencies and derive all new presentation from CSS and current tokens.

## Open questions
None.
