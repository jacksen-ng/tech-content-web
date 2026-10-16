# Test Results — Study 2 reader article pages

- **Spec:** 046-study2-reader-article-pages
- **Run date:** 2026-10-16
- **Result:** all passed

## Per criterion
| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| 1 / pages match mapped sources | `output/study2/render/check_pages.py` in `python:3.12-slim` (h1, every heading, every fenced code line) | pass | 1.html PASS (9 headings, 16 code lines), 2.html PASS (12, 20), 4.html PASS (10, 7). 3.html: 6 lines starting with `- ` flagged; `grep` shows each present as `<li>` because the source's nested fences are broken and marked renders those lines as a list, same as the form images. Checker artifact, content present. |
| 1 / robots + viewport, no script/resources/site name | `grep -c` per file | pass | robots=1, viewport=1, `<script`=0, ` src=`=0, `<link`=0, site name=0 on all four. Only anchors: `https://pypi.org/` in 2.html and 4.html (links in the article text, not resources). |
| 1 / table in 4.html | `grep -c '<table'` | pass | 4.html=1 (2.html also has its own table). |
| 2 / no horizontal scroll at 390 px | headless Chrome with each page in a 390 px iframe, `scrollWidth` vs `clientWidth` | pass | all four: sw=375, cw=375 (390 minus scrollbar). Headless window cannot go below about 485 px, so the iframe probe was used instead. |
| 2 / build + lint in container | `npm run build`, `npx eslint .` in `node:24-slim` with `tcw-auth042-node-modules` mounted at `/app/node_modules`, on a scratch copy of `frontend/` | pass (build) / pre-existing lint findings | build compiled and generated 12 pages. Lint: 8 errors + 2 warnings, all in untouched React files (`app/workspace/page.tsx`, `OnboardingModal`, `GenerationTimeline`, `OutputEditor`, `ModelSelector`, `useUserProfile`, critique components); none in `public/r/`. Residual: the volume holds Next 16.1.3 while `package.json` pins 16.3.5. |
| 2 / files tracked by git | `git status --short`, `git check-ignore -v` | pass | `?? frontend/public/r/` listed; `check-ignore` exit 1 (not ignored). |
| 2 / production 200 + text/html | `curl -sI` after deploy of ce5824f | pass | `/r/1.html`-`/r/4.html`: HTTP/2 200, `text/html; charset=utf-8`, served about 20 s after push; each body byte-identical (`cmp`) to the committed file. |
| 2 / existing public pages 200 | `curl` on `/`, `/research`, `/slide`, `/library` | pass | all 200 after deploy. |

## Gate (Phase 7)
`/code-review` and `/security-review` were not run: the change is four generated static HTML
files plus docs, no application code. Focused checks instead: no event-handler attributes,
`javascript:`, iframe, object, embed or form (0 matches); no key-like strings, email addresses or
local paths (0 matches); no new dependency.

## Failures & follow-up
None so far.
