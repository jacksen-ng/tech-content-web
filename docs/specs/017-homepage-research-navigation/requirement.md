# Requirement — Homepage research navigation

- **Status:** implemented
- **Spec:** 017-homepage-research-navigation

## Problem / why now

The homepage currently places its title, two actions, and a hand-built workspace imitation inside
one oversized hero, so the opening message and subsequent product content read as one mixed surface.
The imitation has also drifted from the live guided-writing workspace. The thesis project needs a
calmer title-only first viewport, clearly separated scroll chapters, a preview captured from the real
workspace, and a dedicated public page that explains the current research behind the system.

## In scope

- Make the homepage content area open with only `AI コーディングの経験を、読まれる技術記事へ。`
  in the first viewport, while retaining the fixed brand navigation above it.
- Move the workspace entry actions and product preview below the first viewport.
- Separate the remaining homepage content into product, specialization, workflow, research, and final
  action chapters that reveal as they enter the viewport.
- Replace the hand-built workspace imitation with a static image captured from the real `/workspace`
  new-article flow after a brief suggestion has been prepared using synthetic demo content.
- Replace the homepage's three anchor links and workspace navbar action with one right-aligned
  `研究について` action linking to `/research`.
- Add a public `/research` page that explains the research background, question, completed study,
  findings, system connection, contribution, limitations, future work, and references.
- Use the current repository research documents as the implementation baseline unless the user supplies
  a newer source before the research-content slice begins.
- Preserve `/slide` as the existing presentation deck and preserve all workspace behavior.

## Out of scope

- Backend, API, SSE, provider, agent-loop, prompt, crawler, data-source, or database changes.
- Changing the workspace workflow, editor, onboarding, library, style guide, or slide deck behavior.
- Importing raw data, analysis code, generated figures, or local-only artifacts from
  `qiita-ai-coding-analysis/` into the frontend.
- Treating likes as article quality, presenting causal claims, predicting likes, or adding a visible
  engagement or quality score.
- A dedicated mobile workflow, CMS, analytics, authentication, new packages, or deployment.
- Git actions, file deletion, or overwriting user research sources.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** `/` is reorganized into viewport-scale chapters. The fixed marketing navigation
  keeps the brand on the left and one research action on the right. A shared marketing navigation is
  available to `/` and `/research`; `/research` must not inherit the application workspace shell. The
  first viewport contains no CTA, subtitle, or preview. Below-fold chapters use normal document scroll
  with enter-viewport reveals and reduced-motion support rather than forced scroll snapping. The product
  chapter owns the real workspace screenshot and the workspace CTA. The research page is static,
  Japanese, citation-aware, and readable as a long-form public page. Static pages have no loading or
  recoverable error state; broken image and missing-route regressions are covered by build/browser tests.
- **Backend/API:** n/a. No endpoint, schema, SSE, provider, agent, grounding, or analyzer contract changes.
  The research page does not create a quality/critique surface and must not convert research findings
  into a score or prediction.
- **Data/DB:** n/a. No schema, GCS, crawler, locked-source, or local Qiita data-layout change. Only curated
  public copy may be derived from repository research documents; raw study artifacts remain local-only.
- **Cross-cutting:** No dependency change and no new trust boundary. Scope remains AI coding, vibe coding,
  and harness engineering. The screenshot uses synthetic demo content and contains no personal data.
  The primary blast radius is homepage route composition, public navigation, `/research` shell routing,
  and the static preview asset. Rollout is frontend-only and requires Docker build/recreate plus browser
  verification. Existing formal-gate and repository-lint limitations remain reported per L-004/L-006.

## Acceptance criteria

1. At the supported desktop viewport, the homepage's first content viewport shows only the approved
   title; its CTA and product preview begin below the fold.
2. Product, specialization, workflow, research, and final-action content read as separate scroll chapters
   and reveal on entry without forced scroll snapping or reduced-motion regressions.
3. The homepage product visual is a screenshot of the live `/workspace` UI in the approved new-article
   brief state, not duplicated workspace markup, and contains only synthetic content.
4. The homepage navigation renders the brand on the left and only `研究について` on the right; the action
   opens `/research`, while the below-fold product chapter still provides access to `/workspace`.
5. `/research` uses the public marketing presentation and covers the approved research sections in
   Japanese with traceable references, associational wording, and explicit limitations.
6. `/research` does not present likes as quality, causal effects, predictions, or engagement scores, and
   imports no raw data, code, or generated study figure from the local-only research sub-project.
7. `/workspace`, `/library`, `/style-guide`, and `/slide` retain their existing application shell, routes,
   and behavior.
8. No dependency or backend file changes; Docker production build passes, the frontend container is
   recreated, focused lint passes, the repository baseline is recorded separately, and browser checks
   pass for `/`, `/research`, `/workspace`, and `/slide`.

## Delegated decisions

- Use normal scrolling with enter-viewport reveal instead of CSS scroll snapping.
- Use a strict single research action in the homepage navbar; move the workspace CTA below the fold.
- Capture the real new-article workflow after brief suggestions are populated with synthetic demo data.
- Add `/research` as a long-form public page and leave the existing `/slide` deck unchanged.
- Use the current repository research documents as the content baseline unless a newer source arrives
  before the research-content slice.

## Open questions

None.
