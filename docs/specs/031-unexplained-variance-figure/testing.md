# Testing — Unexplained-variance hypothesis figure + /slide page

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Figure script
- [ ] Script exits 0 in the project Docker env for both variants and writes
      `fig_unexplained_map.png` + `fig_unexplained_map_slide.png` — verify via the
      documented `docker run` with the CJK font mount, then `ls`.
- [ ] Top-bar rounded values total 100.0 via the re-rounded guard — verify via script
      exiting 0 (guard raises otherwise).
- [ ] No digits appear inside the hypothesis boxes; boxes are dashed; 仮説・未測定 label
      and mediator-exclusion note present; slide variant transparent (corner alpha 0.0)
      and title-free — verify via visual Read of both PNGs + matplotlib imread alpha check.

## Slice 2 — results.md reference
- [ ] EN and JP additions present, wording parallel, JP punctuation full-width — verify
      via read of both sections after running the L-010 normalization pass.

## Slice 3 — /slide page
- [ ] Frontend builds in the container — verify via `docker compose build frontend`.
- [ ] Deck shows 12 pages with 分析結果③ after 分析結果②, wording identical to the
      figure, no numbers in the cards — verify via
      `docker compose up -d --build frontend` + agent browser check.
- [ ] User views `/slide` in their own browser — PENDING until performed (owner: user,
      L-006).
- [ ] All new files appear in `git status` (L-005) — verify via `git status --short`.
