# Requirement — Visual simplification pass

- **Status:** implemented
- **Spec:** 014-visual-simplification-pass

## Problem / why now
The unified visual system from spec 013 improved consistency, but it overused independent containers,
micro-labels, supporting copy, and floating chrome. The workspace reads as two separate products, the
homepage contains too many small textual elements, and the navbar looks like an object hovering above
the interface. The design needs a subtractive refinement pass that makes the product calmer and more
integrated without undoing its new hierarchy.

## In scope
- Merge the workspace's left workflow region and right editor region into one continuous outer work
  surface with one radius, one shadow, and one internal divider.
- Preserve the existing two-column proportions and every workspace interaction/state.
- Remove nonessential homepage microcopy: English eyebrows, numeric principle labels, English workflow
  labels, scroll note, redundant footer copy, and overly detailed supporting descriptions.
- Shorten remaining homepage card and section descriptions while preserving the AI-coding focus, two
  workflows, qualitative research rationale, and primary calls to action.
- Replace both homepage and application floating capsule navbars with full-width transparent navigation
  integrated into the top of their page/shell.
- Use a subtle bottom hairline and optional light backdrop blur for separation, without outer radius,
  ambient shadow, inset margin, or floating-card presentation.
- Keep active application navigation readable through a restrained tonal state rather than a raised
  floating pill.

## Out of scope
- New homepage sections, imagery, page routes, application functionality, or content features.
- Changing workspace width allocation, workflow logic, editor behavior, onboarding, Library, Style
  Guide content, Slide content, API contracts, SSE events, or storage.
- Mobile-specific layouts, dark mode, new dependencies, remote fonts, or generated assets.
- Quality scores, engagement scoring, or decisions on Performance-Prediction framing.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** Homepage content hierarchy is simplified in place; core headings, CTA labels, route
  destinations, and section anchors remain. Homepage and application navigation share a transparent,
  full-width visual treatment but keep their current link sets. Workspace retains the same two child
  components inside one parent frame; child roots lose independent outer radii/shadows and gain an
  internal divider. Default, active, hover, focus, disabled, streaming, modal, and overflow states must
  continue to work. User-facing copy remains Japanese except genuine product/technology names.
- **Backend/API:** No endpoint, schema, SSE, provider, agent-loop, prompt, or quality-number change.
- **Data/DB:** n/a. No data, crawler, source, GCS, or persistence change.
- **Cross-cutting:** No dependency change and no new trust boundary. The primary blast radius is shared
  navbar and workspace-layout CSS; homepage text removal must not remove semantic headings or route
  access. Existing formal-gate and lint-baseline limitations remain reported per L-004 and L-006.

## Acceptance criteria
1. Workspace reads as one continuous rounded work surface with one outer frame and one internal column
   divider; no gap, double shadow, or two separate panel outlines remain.
2. Both workflow choices, active workflow controls, provider row, editor controls, local editing, and
   existing modal/loading/proposal behavior remain unchanged.
3. Homepage no longer renders English eyebrows, numbered micro-labels, English workflow labels,
   `Scroll to explore`, or redundant footer description/copyright-style microcopy.
4. Homepage retains its primary hero, product preview, specialization message, two workflow choices,
   research rationale, final CTA, and route destinations with shorter supporting copy.
5. Homepage and application navbars are full-width transparent top bars with no floating outer capsule,
   page inset, large radius, or ambient card shadow.
6. Application active-route, keyboard focus, settings behavior, and all navigation destinations remain
   clear and functional.
7. Docker production build succeeds, the frontend container is recreated, affected routes are visually
   verified, and changed files pass focused container lint with inherited baseline findings separated.

## Delegated decisions
- The user selected option 1: one full-width transparent navigation treatment across homepage and app.
- Use a subtle bottom hairline and low-opacity blur rather than removing all visual separation.
- Keep short Japanese descriptions where needed for comprehension; remove decorative metadata and
  repeated explanation first.

## Open questions
None.
