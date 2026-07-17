# Test Results — 025 Research page: professor feedback round

Run: 2026-07-17, local Docker + browser automation.

| Criterion | Result |
|---|---|
| Container build | PASS |
| New title (分野/階層的重回帰) in hero | PASS — screenshot |
| 04 comparison table (観点/既存研究/本研究 × 5 rows, ours emphasized) | PASS — screenshot |
| 05 data/method rows with 8,242 / 1,000 / fixed seed / two blocks / VIF < 5 | PASS — screenshot |
| 06 R² 0.207→0.278, β +0.38 / −0.21 / 0.11→0.49 / ≈0 | PASS — screenshot; values cross-checked against qiita-ai-coding-analysis/reports/results.md |
| git status lists modified files | PASS — ResearchPage.tsx, globals.css, spec 025 dir |

Note: `/slide` still carries the old title (user excluded /slide from edits).
