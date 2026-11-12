# Test Results — Study 3 template reader pages

- **Spec:** 051-study3-template-reader-pages
- **Run date:** 2026-11-12
- **Result:** T1, T2, T4-T8 PASS; T3 FAIL for t2 only (kept as generated, see below)

## Per criterion
| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| T1 pipeline fidelity | `output/study3/gen/generate.py` piped into `docker compose run --rm -T --no-deps backend python -`; compare `results.json` with `spec.json` | PASS | three stages per topic (brief_suggest, outline, draft), `workflow=generate_new`, model `gpt-6-luna`, `web_search=true`; all five practice fields equal the user-confirmed text in both the outline and draft briefs; no `error` events; sources 10 / 5 / 10 |
| T2 no fabrication | manual read of each article against its brief and sources | PASS | every version (Claude Code 2.1.319, Next.js 16), command and result is in the brief. Note for the user: t3 adds advice that the workflow decides between all five docs and a subset by change size, which is wider than the brief's limitation sentence; not a version, result or verification claim |
| T3 length and shape | character count excluding whitespace and Markdown; `##` count | FAIL (t2) | t1 608 / t3 625 PASS. t2 834 including its two code blocks (739 prose only), over 750. Shape: t1 and t2 three `##` sections, t3 three plus `## 結び`. t2 kept unmodified because the study evaluates the system's real output; regenerating until it fits would select outputs |
| T4 content fidelity | `output/study3/render/check_pages.py` on a scratch copy | PASS (2nd run) | 13/14/15 PASS. First run flagged 13 and 14 with 3 / 9 character differences caused by the checker counting fence info strings (`text`, `sh`, `gitignore`) and stripping `#` inside code; checker fixed to skip fence lines, content unchanged |
| T5 no method hint and layout | grep for システム / GPT / テンプレート / 条件; article wrapped in a 390 px container, `scrollWidth` vs `clientWidth` in headless Chrome; screenshot of 14 | PASS | only hit is 「必要な条件」 inside the t3 body text; 390/390 on all three pages; screenshot shows wrapped code blocks |
| T6 build | `npm run build` in `node:24-slim` with `tcw-auth042-node-modules` on a scratch copy | PASS | build completed, all routes listed |
| T7 production | curl after push of 699218a | PASS | live about 36 s after push; 13 / 14 / 15 return 200 and their sha256 equals the committed files; `/r/1`-`/r/12` all 404; `/`, `/research`, `/slide`, `/library` 200 |
| T8 form completeness | script: every `##` heading of each article appears in `form_ja.md`, and each URL is present | PASS | 3 + 3 + 4 headings found; `/r/13.html`, `/r/14.html`, `/r/15.html` present |

## Failures & follow-up
- T3 t2 length over the bound is a system behavior finding (concise mode exceeded 700 characters on a topic with code), reported to the user, not fixed in this spec.
- T4 first run was a checker defect, not a page defect. Lesson L-047.

## Gate (Phase 7)
- `/code-review low` ran on the staged diff: one finding, the deletion of `/r/1`-`/r/12`. Intended by
  this spec (in scope, approved by the user on 2026-11-12); no change. The new pages were untracked at
  review time and are covered by T4/T5.
- `/security-review` not invoked: static article HTML and docs only, no request, secret, auth or data
  flow. Focused check: the pages contain no script, URL or key (`grep -c "<script" 13-15.html` = 0).
