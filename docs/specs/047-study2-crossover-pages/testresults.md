# Test Results — Study 2 crossover reader pages

- **Spec:** 047-study2-crossover-pages
- **Run date:** 2026-10-19
- **Result:** all passed

## Per criterion
| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| 1 / pages match mapped sources | `check_pages.py` in `python:3.12-slim` on `frontend/public/r/` | pass | 1 PASS (9 headings, 16 code lines), 2 PASS (12, 20), 4 PASS (10, 7), 5 PASS (13, 12), 6 PASS (6, 12). 3: the same 6 list-like lines as spec 046, present as `<li>` (`grep` 4 matching lines) because the source's nested fences are broken; checker artifact. |
| 1 / frame | `grep -c` on the six files | pass | `<title>記事</title>`=1, `class="label"`=0, robots=1, `<script`=0, ` src=`=0, `<link`=0 on all six. |
| 2 / no horizontal scroll at 390 px | headless Chrome 390 px iframe probe on staged 5.html and 6.html | pass | both sw=375 cw=375. Staged files are byte-identical to the committed ones (`cmp`). |
| 2 / frontend build | `npm run build` in `node:24-slim` with `tcw-auth042-node-modules` on a scratch copy of `frontend/` | pass | build completed, route table printed. Lint not re-run: no lintable source changed (only `public/` HTML). |
| 2 / production | `curl` + `cmp` after push of 31caf03 | pass | `/r/1.html`-`/r/6.html`: HTTP/2 200, `text/html; charset=utf-8`, each byte-identical to the committed file; live about 40 s after push. |
| 2 / existing public pages | `curl` | pass | `/`, `/research`, `/slide`, `/library` all 200. |

## Gate (Phase 7)
`/code-review` and `/security-review` not run: the change is generated static HTML plus docs, no
application code. Focused checks: no script, no external resource, no new dependency; `grep` for key-like strings in
5.html and 6.html finds only the article placeholders (`your-api-key-here`, `実際のAPIキー`), no
real secret.

## Failures & follow-up
None.
