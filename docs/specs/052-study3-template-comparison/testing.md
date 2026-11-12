# Testing — Study 3 template comparison

- **Status:** implemented (2026-11-12, 86d79f7)
- **Spec:** 052-study3-template-comparison

Rows are PASS or FAIL only after the method ran (L-006); each method names the failure it catches (L-016).

- [ ] **T1 — B is deletion only.** `diff` of A and B per topic shows removed lines only, and exactly
  the opening and closing paragraphs. Catches: an accidental body edit.
- [ ] **T2 — C provenance.** `results_c.json` records `concise=false`, `practice_guard=true`, model,
  the brief equal to A's draft brief, and one generation per topic. Catches: a hand-built or
  re-rolled article.
- [ ] **T3 — C facts.** Manual read of C against the brief, sources and A: no invented version,
  result or verification, and no claim contradicting A. Catches: fabricated or conflicting content.
- [ ] **T4 — page fidelity.** `check_pages.py` on 16-19 (shapes checked: headings, lists, code
  fences, tables, links; L-047). Catches: wrong mapping or lost text.
- [ ] **T5 — no hint, layout.** grep pages for 現行 / 簡略 / 詳細 / テンプレート / システム / GPT;
  390 px container overflow check. Catches: a revealing label; phone overflow.
- [ ] **T6 — build.** Host `npm run build` in `frontend/` (quick check; Vercel log is deploy truth).
- [ ] **T7 — production.** After push: 16-19 return 200 with sha256 equal to the committed files;
  13 and 15 unchanged; `/`, `/research`, `/slide`, `/library` 200.
- [ ] **T8 — form script.** `node --check`; the six URLs and the X/Y/Z order equal requirement.md.
