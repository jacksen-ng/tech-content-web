# Implementation — Unexplained-variance hypothesis figure + /slide page

- **Proposed branch:** work continues on `feat/030-lmg-breakdown-slides` if created, else
  proposed with 030's batch (git actions remain per-action approvals at Phase 8)
- **Phase 8 outcome (2026-07-18):** user chose LOCAL-ONLY for the whole 029–031 batch —
  git batch cancelled; new files excluded via `.git/info/exclude`, tracked edits left
  uncommitted.

## Slices

1. **Figure script** — `qiita-ai-coding-analysis/scripts/plot_unexplained_map.py`: loads
   the three block values from `phase3_results.json` (same loader shape as
   `plot_variance_decomposition.py`), draws the emphasized-gray bar + dashed hypothesis
   boxes, report/slide variants via `chart_style.save_variant`; rounded-total guard per
   L-009. Run in Docker with the scratchpad CJK font mount; normalize punctuation per
   L-010. Surface: research sub-project.
2. **results.md reference** — one short paragraph + figure line, EN (Part I) and JP
   (Part II), appended to the §2b area; JP spliced by line number with full-width
   punctuation. Surface: research sub-project.
3. **/slide page** — `frontend/app/slide/page.tsx`: `SlideKind` + `'unexplained'`, slide
   entry after 分析結果②, renderer with muted bar + dashed cards, `CircleHelp` icon
   import. Container build + browser check. Surface: tcw-frontend.

## Authorized Tier-2 actions

Creating/editing the files above; Docker figure generation; container frontend build/run;
testresults.md. No git actions, no deletes, no dependency additions.

## Deviation log

- Phase 7 gate fixes (5 verified findings, all applied):
  - 分析設計 subtitle count 「次の2枚」 went stale when this spec added a third result
    slide → replaced with count-free 「続くスライドで示す」 (L-008 second hit).
  - results.md EN/JP paragraphs rewritten to use the four hypothesis labels verbatim
    (未測定の内容品質 / 拡散のダイナミクス / モデル外の関係 / ランダムな変動) so deck,
    figure, and report share one taxonomy.
  - Dashed connector x-positions in `plot_unexplained_map.py` now derived from the
    subject segment's bounds instead of hardcoded offsets (L-009 second hit).
  - Segment definitions + rounded-total guard extracted to `chart_style.load_segments`;
    both decomposition and unexplained scripts consume it (duplication removed).
  - `/slide` unexplained renderer selects the subject segment via a structural
    `subject: true` flag instead of string equality on the Japanese label.
