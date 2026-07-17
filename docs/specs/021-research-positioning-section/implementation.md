# Implementation — 021-research-positioning-section

- **Status:** implemented
- **Spec:** 021-research-positioning-section

## Slices

### Slice 1 — Add the section and renumber
- `frontend/components/research/ResearchPage.tsx`:
  - New `ResearchPositioning` component using `ResearchSection` + existing classes
    (`research-section-lead`, `research-contribution-grid`, `research-data-rows`,
    `research-source-note`), copy exactly as approved in design.md.
  - Insert per the approved placement option, wrapped in `ScrollReveal` like siblings.
  - Renumber subsequent `number` props to keep 01–09 sequential.
- No CSS changes; no other files.

## Proposed branch
None — lands on `main` per repo's single-branch flow (git actions per-action approved).

## Tier-2 actions this spec authorizes
- The ResearchPage.tsx edit; containerized build/run for verification; testresults.md writes.

## Deviation log
(empty)
