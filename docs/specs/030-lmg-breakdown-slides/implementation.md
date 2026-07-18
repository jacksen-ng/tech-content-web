# Implementation — LMG within-block breakdown + result slides in /slide

- **Proposed branch:** `feat/030-lmg-breakdown-slides` (creating it is a git action, approved per-action at Phase 8)
- **Phase 8 outcome (2026-07-18):** user chose to keep this batch LOCAL-ONLY — no branch,
  no commit, no push. All new files are listed in `.git/info/exclude`; tracked-file edits
  (page.tsx, results.md) remain uncommitted working-tree changes.

## Slices

1. **LMG formalization** — `qiita-ai-coding-analysis/scripts/lmg_decomposition.py` (promoted
   from the session scratchpad script): rebuild the Phase 3 design matrix from
   `data/features.csv`, hard-verify Block 1/2 R² against `reports/phase3_results.json`,
   compute LMG for Block 1 groups (followers / age / hour / weekday) and Block 2 variables
   (conditional on Block 1), write `reports/lmg_results.json`. Runs via
   `docker run --rm -v <project>:/app python:3.12-slim /app/.venv/bin/python …`.
   Surface: research sub-project (self-contained, no skill).
2. **Figures** — new `scripts/plot_variance_breakdown.py` (reads `lmg_results.json`; report +
   slide variants); extend `scripts/plot_variance_decomposition.py` with a slide-variant
   output while leaving the existing report PNG untouched. Regenerate figures in Docker.
   Surface: research sub-project.
3. **results.md LMG section** — parallel EN (Part I) / JP (Part II) subsection after the
   main-results section: method one-liner, within-block share table, negative-direction and
   n.s. flags, figure reference. Surface: research sub-project.
4. **/slide result slides** — `frontend/app/slide/page.tsx`: two new `Slide` entries after
   分析設計, new `SlideKind` values `'decomposition'` and `'breakdown'` with renderers in
   `SlideContent`, data constants for segments/rows, 分析設計 subtitle update, `ListTree`
   icon import. Surface: tcw-frontend.

## Authorized Tier-2 actions

Creating/editing the files above; running the research scripts and figure generation in
Docker; container frontend build/run for verification; writing testresults.md. No git
actions, no deletes, no dependency additions.

## Deviation log

- Shares displayed with one decimal instead of integers: integer rounding makes Block 2
  total 101%, violating the sum-to-100 acceptance criterion; design.md numbers updated to
  match. Intent (within-block shares summing to 100) unchanged.
- Phase 7 gate fixes (13 verified findings, all applied):
  - `fig_variance_decomposition.png` (spec-029 artifact) intentionally regenerated —
    supersedes the "byte-identical" acceptance criterion. The gate confirmed its in-bar
    label overflows the 7.1% segment; narrow segments now get an above-bar callout with a
    leader line (mirrors the React >= 15% guard).
  - `/slide` coherence fixes beyond the literal spec text: 分析設計 variable lists now match
    the actual Phase 3 model, and the 期待される知見 slide was reworded to 知見の活用
    (results now exist; bullets grounded in results.md, number-free).
  - New shared `scripts/chart_style.py` (font plumbing + save variant) replacing duplicated
    code in both plot scripts; dead `japanize_matplotlib = None` sentinel removed.
  - `plot_variance_breakdown.py` now derives 有意でない/負の関連 flags from
    `phase3_results.json` p-values/signs and sorts rows by share (no stale hardcoded flags),
    and both plot scripts guard rounded totals with `round(sum, 1)` (no strict
    float-equality false positives).
  - `lmg_decomposition.py`: bare asserts replaced with explicit raises; LMG telescoping-sum
    invariant now hard-checked (1e-9) before writing JSON.
  - Full-width punctuation normalized across the new JP copy (results.md §2b, figure notes,
    /slide legend and notes).
