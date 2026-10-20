# Testing — Study 2 v2 reader pages

- **Status:** implemented (2026-10-20, 64440ac)
- **Spec:** 049-study2-v2-reader-pages

Per L-006 a row is PASS or FAIL only after its method ran; per L-016 each method names the
failure it catches.

## Slice 1
- [ ] **T1 — content fidelity.** `check_pages.py` on 7-12: H1 equals the source first line, every
  heading and list item from the source appears in the page text, and the page text has no
  characters beyond the source text (ratio check). Catches: a wrong mapping, a dropped section,
  or leftover template/label text.
- [ ] **T2 — no method hint.** grep the six pages for 「システム」「GPT」「ChatGPT」「条件」「記事 \d」 and the
  file names; none may appear outside the article body text itself. Catches: a label or comment
  that reveals the writing method.
- [ ] **T3 — layout.** Screenshots of one system page and one GPT page at 390 px and 1280 px
  width in Chrome; `document.documentElement.scrollWidth <= innerWidth`. Catches: overflow on
  phones.
- [ ] **T4 — build.** Frontend `npm run build` in the container passes.
- [ ] **T5 — production.** After push: `/r/7.html`-`/r/12.html` return 200 and match the committed
  bytes (sha256); `/r/1.html`-`6.html`, `/`, `/research`, `/slide`, `/library` return 200.
  Catches: a deploy that did not pick up the files, or broke existing pages.
