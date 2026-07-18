# Test Results — Unexplained-variance hypothesis figure + /slide page

Run date: 2026-07-18. Environment: project Docker + scratchpad CJK font mount (as spec 030).

## Slice 1 — Figure script

- [x] Both variants exit 0 and write `fig_unexplained_map.png` / `fig_unexplained_map_slide.png`
      — PASS (documented `docker run` printed both `saved` lines; files present).
- [x] Rounded top-bar total guard — PASS (script exited 0; guard raises on any non-100.0
      re-rounded total; suptitle percentage also derived from `phase3_results.json`).
- [x] No digits in hypothesis boxes; dashed borders; 仮説・未測定 label +
      mediator-exclusion note; slide variant transparent and title-free — PASS (visual
      Read of the report PNG confirms all elements with full-width punctuation;
      matplotlib imread corner alpha 0.0 for the slide variant).

## Slice 2 — results.md reference

- [x] EN (line 93) and JP (line 249) additions parallel; JP punctuation full-width after
      the L-010 normalization pass — PASS (grep + read of both lines).

## Slice 3 — /slide page

- [x] Frontend builds in the container — PASS (`docker compose build` via
      `docker compose up -d --build frontend` completed; page serves 200).
- [x] Deck shows 12 pages; 分析結果③ renders after 分析結果② with the muted bar, four
      dashed number-free cards, and the footnote — PASS (agent browser check, slide 08/12
      screenshot in session transcript).
- [ ] User views `/slide` in their own browser — PENDING (owner: user, L-006).
- [x] Phase 7 gate fixes re-verified — PASS (all four figures regenerated after the
      chart_style refactor with no visual regression; container rebuilt; slide 05 shows
      the count-free subtitle and slide 08 renders unchanged; results.md JP line 249 and
      EN line 93 now carry the verbatim four-label taxonomy).
- [x] All new files appear in `git status` (L-005) — PASS (spec dir, script, two PNGs
      listed untracked; page.tsx and results.md listed modified).
