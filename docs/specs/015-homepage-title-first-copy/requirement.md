# Requirement — Homepage title-first copy

- **Status:** implemented
- **Spec:** 015-homepage-title-first-copy

## Problem / why now

The homepage still contains supporting small text that competes with its main headings. The user wants
a calmer title-first presentation while retaining the useful explanations inside cards.

## In scope

- Remove the homepage hero supporting sentence.
- Remove small section-level supporting paragraphs that sit outside cards.
- Remove workflow step rails and all step labels.
- Preserve navigation text, action labels, headings, icons, and card descriptions.
- Tighten spacing where removed elements would otherwise leave visible gaps.

## Out of scope

- Removing homepage sections or cards.
- Changing card descriptions, navigation destinations, actions, product preview content, or app pages.
- New dependencies, assets, backend/API changes, mobile-specific work, or quality-number surfaces.

## Impact map

- **Frontend/UX:** `HomePage.tsx` loses non-card supporting paragraphs and workflow step data/rendering;
  `globals.css` removes corresponding step-rail rules and adjusts heading/card spacing. Existing sections,
  links, icons, and card descriptions remain.
- **Backend/API:** no change.
- **Data/DB:** no change.
- **Cross-cutting:** no dependency or trust-boundary change. Blast radius is homepage layout only.

## Acceptance criteria

1. The hero renders its main title and actions without a supporting sentence.
2. Section-level supporting paragraphs outside cards no longer render.
3. Workflow cards retain their titles and descriptions but render no numbered steps or step labels.
4. Principle and research-item card descriptions remain visible.
5. Navigation, actions, sections, cards, and route destinations remain functional.
6. Docker build succeeds, the frontend container is recreated, and focused verification passes.

## Delegated decisions

- Preserve card descriptions as explicitly requested by the user.
- Treat workflow step labels as removable small text, including their numbers and connector rails.

## Open questions

None.
