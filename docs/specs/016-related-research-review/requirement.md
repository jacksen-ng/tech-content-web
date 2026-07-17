# Requirement — Related research review

- **Status:** implemented
- **Spec:** 016-related-research-review

## Problem / why now

The repository contains a completed local Qiita likes-variance study and a research-informed
product roadmap, but it has no thesis-level related-work document that connects the study to
developer knowledge-sharing research, community-response research, technical-context and
reproducibility studies, and generative-AI documentation support. The supplied Japanese review
contains useful material, but its temporary citation markers are not portable and some proposed
methods go beyond the completed fixed analysis.

## In scope

- Add `docs/research/related-work.md` in Japanese.
- Position the project as a study of community response to AI-coding articles on a Japanese,
  article-oriented knowledge-sharing platform.
- Distinguish community response from article quality and avoid causal claims.
- Relate the completed hierarchical-regression design to prior work on author attributes,
  content structure, code explanation, reproducibility, technical context, obsolescence, and
  human-in-the-loop technical-document generation.
- Replace temporary citation markers with stable source links and a bibliography.
- Separate evidence supporting the completed study from future-work proposals.
- Add a short `docs/research/README.md` index for the new research-documents directory.

## Out of scope

- Changing the completed Qiita sample, feature table, regression model, notebook, or results.
- Adding stocks, page views, negative-binomial regression, or new content features to the live study.
- Changing backend prompts, frontend surfaces, the quality construct, crawler sources, or deployment.
- Claiming that likes measure quality, that associations are causal, or that adjacent-platform
  findings automatically generalize to Qiita.
- Adding packages, deleting files, or performing git operations.

## Impact map

- **Frontend/UX:** n/a. No user-facing application surface changes.
- **Backend/API:** n/a. No endpoint, prompt, provider, grounding, or SSE change.
- **Data/DB:** no data or schema change. The completed local Qiita study remains fixed.
- **Cross-cutting:** adds thesis-level documentation under `docs/research/`. Stable links and
  bibliographic metadata replace non-portable citation tokens. Numeric claims remain attributed to
  their source and are not rendered as application quality metrics. The six production crawler
  sources and sibling-repository boundary remain unchanged.

## Acceptance criteria

1. `docs/research/related-work.md` clearly states the research gap and the role of adjacent evidence.
2. The review distinguishes likes/community response from quality and uses associational language.
3. Claims about Qiita scale, AI-tool adoption, and cited empirical findings have traceable sources.
4. Completed methods and results match the existing Qiita study; unimplemented suggestions are
   explicitly labeled as future work.
5. No temporary `turn...` citation markers remain.
6. `docs/research/README.md` explains the directory and links the review to the completed study.

## Delegated decisions

- The user selected repository-level storage under `docs/research/` rather than the local analysis
  report directory.
- The review will be a standalone Japanese document, not appended to `results.md`.
- When source versions disagree, use the conservative claim and identify the source version.

## Open questions

None.
