# Implementation — Qiita variance-decomposition chart

- **Proposed branch:** codex/qiita-variance-decomposition-chart; creating or switching branches
  remains a separately approved git action.

## Slices

1. Add `qiita-ai-coding-analysis/scripts/plot_variance_decomposition.py` to load existing Phase 3
   aggregate results and write `reports/figures/fig_variance_decomposition.png`.
2. Run the script in Docker, inspect its output, and record evidence in `testresults.md`.

## Authorized Tier-2 actions

After spec approval: create the scoped Python script, create the new PNG report artifact, run the
documented Docker command, and update the spec/test-result documents. Git actions and deletes
remain separately approved per action.

## Deviation log

- The initial container image rendered Japanese labels as missing-glyph boxes. The final run uses
  a temporary, read-only mount of the host's system CJK font and applies it directly to chart text;
  the temporary copy was removed after verification.
