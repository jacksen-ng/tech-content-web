# Test Results — LMG within-block breakdown + result slides in /slide

Run date: 2026-07-18. Environment: project Docker (`python:3.12-slim` + project `.venv`) for
research scripts; `docker compose` for the frontend. Host CJK font mounted read-only from a
scratchpad copy (`/System` is outside Docker file sharing; same approach as spec 029).

## Slice 1 — LMG formalization

- [x] Script exits 0 in Docker and writes `reports/lmg_results.json` — PASS
      (`docker run --rm -v …:/app python:3.12-slim /app/.venv/bin/python /app/scripts/lmg_decomposition.py`
      printed `saved /app/reports/lmg_results.json`).
- [x] Reconstruction check passes (block1/block2 R² vs `phase3_results.json` within 1e-6) —
      PASS (script hard-fails otherwise and exited 0; JSON records both values matching to
      15+ digits).
- [x] Sums invariant — PASS (heredoc check with `-i`: block1 residual 2.78e-17, block2
      residual 5.55e-17; one-decimal shares total exactly 100.0 for both blocks).

## Slice 2 — Figures

- [x] Three new PNGs exist under `reports/figures/` — PASS (`ls`: fig_variance_breakdown.png,
      fig_variance_breakdown_slide.png, fig_variance_decomposition_slide.png).
- [x] Slide variants transparent + no internal suptitle; shares/flags match
      `lmg_results.json` — PASS (visual Read of all three PNGs; corner-pixel alpha 0.0 for
      both slide variants via matplotlib imread; re-verified after the Phase 7 fixes).
- [x] Spec-029 report PNG — criterion SUPERSEDED at the Phase 7 gate (confirmed in-bar
      label overflow on the 7.1% segment). Checksum was identical up to the gate
      (SHA-256 4b25fc50…f5402); the figure was then intentionally regenerated with the
      narrow-segment callout fix — PASS by visual Read (label sits above the bar with a
      leader line, no overlap).

## Slice 3 — results.md LMG section

- [x] EN and JP subsections present, numbers identical to `lmg_results.json` rounding —
      PASS (EN §2b at line 69, JP §2b at line 223; shares 66.9/25.9/4.8/2.4 and
      45.7/21.8/17.2/8.6/5.1/1.6 match the verified JSON output).
- [x] Negative flag on code blocks + n.s. marks on 曜日/時間帯/タグ/外部リンク — PASS
      (both language versions carry 負の関連/negative association and 有意でない/n.s.).

## Slice 4 — /slide result slides

- [x] Frontend builds in the container — PASS (`docker compose build frontend` completed).
- [x] Deck renders the two new slides with numbers matching `results.md`; 分析設計 subtitle
      updated — PASS (agent browser check after `docker compose up -d --build frontend`:
      slides 06/07 of 11 render the stacked bar, breakdown bars, n.s. muting, 負の関連 tag,
      and the new 分析設計 subtitle; screenshots in session transcript).
- [x] Phase 7 gate fixes re-verified in the running app — PASS (container rebuilt and
      recreated; slide 05 shows the corrected model variable lists, slide 08 shows the
      知見の活用 rewording; slides 06/07 unchanged).
- [ ] User views `/slide` in their own browser — PENDING (owner: user; L-006 — not marked
      PASS until the user has looked).
- [x] All new files appear in `git status` (L-005) — PASS (`git status --short` lists the
      spec set, two scripts + one modified script, lmg_results.json, three new figures, and
      frontend/app/slide/page.tsx as modified).
