# Requirement — Add 研究の位置付け section to the research page

- **Status:** implemented
- **Spec:** 021-research-positioning-section

## Problem / why now
The `/research` page presents background, questions, design, results, system connection,
contribution, limitations, and references — but never states explicitly where this study stands
relative to the adjacent literature (the positioning argument of `docs/research/related-work.md`
§1/§7). For the thesis advisor audience, the defensible-gap narrative (three-condition
intersection, contrast with the four literature clusters) is the core of the research defense and
should be visible on the page.

## In scope
- One new section 研究の位置付け on `/research`, content derived from
  `docs/research/related-work.md` §7 (three-condition intersection, cluster contrasts, honest
  scope caveat).
- Renumbering of subsequent section labels (hardcoded "01"–"08" strings).

## Out of scope
- Any change to existing section copy, the hero, navigation, or the references list.
- Any new CSS class or visual pattern (reuse existing research-page styles only).
- Any new numerical claim — the section stays number-free; ΔR² remains rendered only in 主な結果.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** `frontend/components/research/ResearchPage.tsx` only — one new section
  component + renumbered `number` props. Placement and layout are Tier-1 decisions resolved in
  `design.md`. Copy is Japanese, no emoji.
- **Backend/API:** n/a.
- **Data/DB:** n/a.
- **Cross-cutting:** no new dependency; no quality-number surface (section is number-free by
  design, keeping the §8.1 no-engagement-scoring position intact); deploy via existing
  frontend workflow on push.

## Acceptance criteria
1. `/research` renders a 研究の位置付け section whose copy matches the approved design.md.
2. Section numbering on the page remains sequential (01–09) with no duplicates or gaps.
3. No new CSS classes are introduced; the section reuses existing research-page patterns.
4. The new section contains no numerals presented as findings (number-free).
5. Verified in the containerized build and on the deployed site after push.

## Delegated decisions
(placement and layout are presented as options in design.md for explicit user choice)

## Open questions
(none — pending design option selection at the spec gate)
