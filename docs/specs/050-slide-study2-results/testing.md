# Testing — Add study 2 results to the /slide deck

- **Status:** implemented (2026-10-30)
- **Spec:** 050-slide-study2-results

Per L-006 a row is PASS or FAIL only after its method ran. Applies L-020 (executable deck
invariant), L-008 (sweep claims when framing changes), L-009 (numbers derived from the stats source).

## Slice 1 — Deck content
- [ ] **T1 — deck invariant.** A Python check (container) parses `slides` in `page.tsx`: exactly 15
  entries; slide 1 title equals `AIコーディング記事のコミュニティ反応分析と執筆支援`; eyebrows of
  slides 12-15 are 評価実験 / 評価実験の結果 / 読者の声 / 研究の意義. Catches: a wrong count, title
  drift, a misplaced slide.
- [ ] **T2 — numbers trace to the analysis.** The same check reads `evaluationMetrics` and
  `bestArticle` and compares them with `output/study2/v2/analysis/results.json`
  (`main.{clear,retry,good,correct}.{system,gpt}` rounded to two decimals; `best.system`,
  `best.expected` rounded to an integer). Catches: a typo or a number not from the analysis.
- [ ] **T3 — wording sweep.** grep the page for 「同等」「優れ」「上回」「p =」「今後」 and emoji
  codepoints; none may appear in the new slides. Re-read slides 1, 4, 9, 15 for claims the new
  results contradict. Catches: overclaiming, future-plan text, emoji.

## Slice 2 — Verify and ship
- [ ] **T4 — build and lint.** `npm run lint` and `npm run build` in `node:24-slim` pass (the two
  pre-existing `app/workspace/page.tsx` lint errors are recorded as pre-existing, not new).
- [ ] **T5 — render.** In Chrome against a local production server: slides 1, 4, 12, 13, 14, 15 at
  1280 x 800 show all content without vertical scroll inside the card and without horizontal page
  scroll; ArrowRight from slide 1 reaches `15 / 15`. Catches: overflow, broken navigation.
- [ ] **T6 — production.** After push: `/slide` returns 200 and its HTML contains the new title;
  `/`, `/research`, `/library`, `/r/7.html` return 200.
