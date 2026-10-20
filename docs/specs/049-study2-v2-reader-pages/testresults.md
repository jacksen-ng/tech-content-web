# Test Results — Study 2 v2 reader pages

- **Spec:** 049-study2-v2-reader-pages
- **Run date:** 2026-10-20
- **Result:** all passed

| Criterion | Result | Who | Evidence |
|---|---|---|---|
| T1 content fidelity | PASS | agent | `output/study2/v2/render/check_pages.py` in `python:3.12-slim` on pages built into a scratch dir: 7-12 PASS (H1 = source first line, every heading and list item present, page text equal to source text). Negative run: 10.html copied over 7.html -> FAIL (h1 mismatch); a label 「記事 1（システム）」 injected into 8.html -> FAIL (479 vs 470 chars). The first version used a ±3% length ratio, which missed the injected label; tightened to exact equality with `<title>` excluded |
| T2 no method hint | PASS | agent | grep for システム / GPT / ChatGPT / 条件 / 記事 N / file names: only 「完成条件」「条件」 inside article body text (7, 11) |
| T3 layout | PASS | agent | production, Chrome: desktop 1456 px — scrollWidth <= innerWidth, H1 styling identical for a system (7) and GPT (10) page. Window resize did not apply, so phone width was measured with a same-origin 390 px iframe per page: scrollWidth 375-390 <= 390 for all six, one H1 each. Headless Chrome `--window-size=390` screenshots were not usable (headless minimum viewport width) |
| T4 build | PASS | agent | `npm run build` in `node:24-slim` with `tcw-auth042-node-modules` on a scratch copy of `frontend/` |
| T5 production | PASS | agent | after 64440ac: /r/12.html live in 45 s; /r/7-12 sha256 equal to the committed files; /r/1, /r/6, /, /research, /slide, /library 200 |

## Notes
- `build_html.py` was run on the host Python (a string-substitution script with no dependencies); the
  page build and checks ran in containers.
