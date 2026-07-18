# Requirement — Qiita variance-decomposition chart

- **Status:** implemented
- **Spec:** 029-qiita-variance-decomposition-chart

## Problem / why now

The completed local Qiita AI-coding analysis reports that external factors, measured content
structure, and residual variance account for different portions of variation in log likes. The
user selected a single, presentation-ready chart to make this decomposition immediately legible.

## In scope

- Create one reproducible Python chart script for the completed local research project.
- Create one new PNG report artifact with a 100% horizontal stacked bar for external factors
  (20.7%), the incremental contribution of content structure (7.1%), and unexplained variance
  (72.2%).
- Add concise Japanese annotations that identify the measured variables within the first two
  segments and explain the residual segment without implying causality.
- Read the values from the existing Phase 3 result JSON rather than duplicating them as new
  analysis results.

## Out of scope

- Re-running or changing the statistical model, sample, data, feature definitions, or conclusions.
- Editing existing result figures, reports, application UI, backend, deployment, or dependencies.
- Claiming causal effects or assigning specific unmeasured causes a numerical share.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** n/a; the deliverable is a local research-report PNG, not product UI.
- **Backend/API:** n/a; no endpoint, provider, agent loop, or product quality-number surface changes.
- **Data/DB:** n/a; the script reads the existing aggregate Phase 3 JSON only and does not change
  raw data, features, sources, crawler behavior, or schemas.
- **Cross-cutting:** Within the AI-coding research scope and local-only project boundary. No new
  dependency, network, secret, deployment, git, or delete action is required. The only blast
  radius is a misleading research presentation if labels or proportions disagree with Phase 3.

## Acceptance criteria

1. A new Python script reads `reports/phase3_results.json` and produces a new PNG without
   modifying existing report artifacts.
2. The chart shows 20.7%, 7.1%, and 72.2%, rounded consistently from the hierarchical Phase 3
   results, in one 100% horizontal stacked bar.
3. Labels distinguish measured associations from the residual and avoid causal wording.
4. The output is visually legible and the segment totals equal 100.0% after displayed rounding.
5. The script runs successfully in the project's documented Docker Python environment.

## Delegated decisions

- The user selected option A: a single 100% horizontal stacked bar with annotations for all three
  variance components.

## Open questions

(empty)
