# Requirement — LMG within-block breakdown + result slides in /slide

- **Status:** implemented <!-- user in-browser view of /slide still pending; all other criteria verified -->
- **Spec:** 030-lmg-breakdown-slides

## Problem / why now

Spec 029 charted the three-block variance decomposition (external 20.7% / content +7.1% /
unexplained 72.2%), but the within-block composition ("how much of the 20.7% is follower
count?") exists only as an ad-hoc scratchpad computation from this session. The user is
building a presentation and needs (a) those LMG relative-importance numbers formalized so
every displayed figure traces to `reports/results.md`, (b) presentation-ready figure variants
for an external PPT, and (c) the results rendered as slides in the app's `/slide` deck for
preview.

## In scope

- Formalize the LMG (averaged-over-orderings incremental R²) decomposition as a script in
  `qiita-ai-coding-analysis/scripts/`, writing a machine-readable
  `reports/lmg_results.json`; the script must reproduce the Phase 3 Block 1 / Block 2 R²
  exactly before reporting shares (hard failure otherwise).
- Add an LMG subsection to `reports/results.md` (both Part I English and Part II Japanese).
- New breakdown figure (external-factor and content-structure within-block shares), report
  version + slide version (transparent background, no internal title).
- Slide variant of the existing `fig_variance_decomposition.png` (transparent, no title) for
  the user's external PPT; the report version stays untouched.
- Two new result slides in `frontend/app/slide/page.tsx` (three-block split + within-block
  breakdown) rendered natively in React, numbers matching `results.md`; update the stale
  分析設計 slide subtitle that still claims results are pending.

## Out of scope

- Re-running or changing the statistical model, sample, features, or Phase 3 conclusions
  (LMG is a re-expression of the already-fitted OLS R², not a new model).
- The `/research` page, the deck's pre-025 title, and all other `/slide` content.
- Any engagement-scoring or recommendation UI (§8.1 stays closed).
- Committing `data/` or any raw data (stays local per project rule).

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** `frontend/app/slide/page.tsx` only — two new slide entries with two new
  `SlideKind` renderers (CSS stacked bar + share bars), one subtitle string update. No new
  routes, components dirs, hooks, or API calls; deck stays a static client page.
- **Backend/API:** n/a.
- **Data/DB:** n/a — scripts read the local `data/features.csv` and existing
  `reports/phase3_results.json` aggregates only; no crawler/source/GCS change.
- **Cross-cutting:** research sub-project stays local-only and outside CI deploy paths; no
  new dependency (numpy/pandas/matplotlib already pinned; frontend gets no new package).
  Displayed-number red line: every slide number must trace to `results.md`, which itself
  traces to `lmg_results.json` / `phase3_results.json`. L-005 applies: new files must show
  in `git status` before the frontend slice is called shippable (research `data/` stays
  untracked by design; figures/scripts/reports are tracked).

## Acceptance criteria

1. `scripts/lmg_decomposition.py` runs in the project Docker environment, fails hard if the
   reconstructed Block 1 / Block 2 R² differ from `phase3_results.json` beyond 1e-6, and
   writes `reports/lmg_results.json` where Block 1 LMG values sum to Block 1 R² and Block 2
   LMG values sum to ΔR² (within 1e-9).
2. `reports/results.md` gains a parallel EN/JP LMG subsection whose numbers match
   `lmg_results.json` after rounding, flags the code-block share as a negative association,
   and marks non-significant variables.
3. Four figure files exist under `reports/figures/`: breakdown report + slide variants, and
   a slide variant of the spec-029 decomposition chart; slide variants have transparent
   backgrounds and no internal chart title; the spec-029 report PNG is byte-identical to
   before.
4. `/slide` shows two new result slides after 分析設計 whose numbers match `results.md`;
   the 分析設計 subtitle no longer claims results are pending; the frontend builds in the
   container and the deck renders correctly in the browser.

## Delegated decisions

- Breakdown presented as within-block shares summing to 100% per block (not points of total
  variance) to avoid rounding mismatch against the 20.7 headline — recommended, accepted via
  方案 B discussion.
- `/slide` renders the charts natively in React (not embedded PNGs) for visual consistency
  with the deck and resolution independence; matplotlib PNGs remain the artifacts for the
  external PPT — recommended in design.md.

## Open questions

(empty)
