# Requirement — Shorten research title and consolidate positioning

- **Status:** implemented
- **Spec:** 027-research-title-positioning

## Problem / why now

The `/research` hero still foregrounds the statistical method in a long title, while the user has
chosen a shorter title that foregrounds the subject and contribution. Section 04 currently repeats
the same positioning argument across two comparison tables and six cards. The page should state the
English-centred prior-work context, the limited Japanese-language coverage found in the review, and
the Japanese writing-support contribution in one defensible comparison.

## In scope

- Replace the research hero title with `AIコーディング記事のコミュニティ反応分析と執筆支援`.
- Consolidate section 04 into one five-row comparison table covering target field, language area,
  platform, author-factor treatment, and connection to writing support.
- State that prior work is concentrated in English-language Q&A/discussion platforms and that
  Japanese article-platform research is limited within the reviewed search scope.
- Connect the study explicitly to support for people writing AI-coding articles in Japanese.
- Replace the separate why-Qiita cards with one concise explanatory sentence.
- Preserve the search-scope disclaimer and the existing references section.

## Out of scope

- Statistical results, research questions, study design, references, future plans, or system workflow.
- `/slide`, other frontend routes, backend behavior, data, dependencies, deployment, or Git actions.
- Claims that Japanese-language prior work does not exist.

## Impact map

- **Frontend/UX:** Edit only `frontend/components/research/ResearchPage.tsx`; reuse the existing hero,
  comparison-table, lead, and source-note styles. The default state is static content; loading,
  empty, and error states are not applicable. The title uses an intentional phrase-level line break.
- **Backend/API:** n/a; no API, agent-loop, provider, or numeric-quality surface changes.
- **Data/DB:** n/a; no schema, GCS, crawler, or source-list changes.
- **Cross-cutting:** No dependency, security, privacy, or rollout change. Scope remains the Japanese
  AI-coding thesis surface. Blast radius is limited to `/research` hero and section 04.

## Acceptance criteria

1. The hero renders the exact approved short title with a stable phrase-level line break.
2. Section 04 renders exactly one comparison table with the approved five rows.
3. The section uses bounded wording: English-language research is the main body of reviewed work;
   Japanese-language article-platform work is limited within the search scope, not nonexistent.
4. The section explains why Qiita is used and how the study connects to Japanese writing support
   without separate card grids.
5. The existing references, study results, numbers, and all other sections remain unchanged.
6. Container build, project-wide lint, changed-file lint, and a 1280px browser walk are recorded.

## Delegated decisions

- The user selected the exact short title.
- Recommended consolidation: one table plus a short why-Qiita sentence and the existing bounded
  disclaimer; redundant gap table and card grids are removed.

## Open questions

(empty)
