# Testing — LMG within-block breakdown + result slides in /slide

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — LMG formalization
- [ ] Script exits 0 in the project Docker env and writes `reports/lmg_results.json` — verify via
      `docker run --rm -v …/qiita-ai-coding-analysis:/app python:3.12-slim /app/.venv/bin/python /app/scripts/lmg_decomposition.py`.
- [ ] Reconstruction check passes: reported block1/block2 R² match `phase3_results.json`
      within 1e-6 (script hard-fails otherwise) — verify via script output.
- [ ] Sums invariant: Block 1 LMG values sum to Block 1 R² and Block 2 LMG values sum to
      ΔR², each within 1e-9; per-block shares sum to 100.0 after rounding — verify via a
      `docker run --rm -i … python -` heredoc check on the JSON (L-003: pass `-i`).

## Slice 2 — Figures
- [ ] `fig_variance_breakdown.png` + `fig_variance_breakdown_slide.png` +
      `fig_variance_decomposition_slide.png` exist under `reports/figures/` — verify via `ls`.
- [ ] Slide variants are transparent-background and carry no internal suptitle; breakdown
      shares/flags match `lmg_results.json` — verify via Read (visual inspection) of each PNG.
- [ ] Spec-029 report PNG unchanged — verify via checksum compare before/after regeneration.
      SUPERSEDED by Phase 7 gate finding (in-bar label overflow): the report PNG is now
      intentionally regenerated with the narrow-segment callout fix; verify instead via
      visual Read that no label overflows its segment.

## Slice 3 — results.md LMG section
- [ ] EN and JP subsections present and number-identical to `lmg_results.json` rounding —
      verify via side-by-side read of the section against the JSON.
- [ ] Code-block share flagged as negative association; 曜日/時間帯/タグ/外部リンク marked
      not significant — verify via read of the section.

## Slice 4 — /slide result slides
- [ ] Frontend builds in the container — verify via `docker compose build frontend`.
- [ ] Deck renders the two new slides with numbers matching `results.md`, and the 分析設計
      subtitle no longer claims results are pending — verify via
      `docker compose up -d --build frontend` + browser check at `/slide` (owner: user,
      recorded PENDING until performed — L-006).
- [ ] All new files appear in `git status` (L-005) — verify via `git status --short` listing
      the spec docs, scripts, JSON, figures, and page.tsx modification.
