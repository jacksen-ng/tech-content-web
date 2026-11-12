# Test Results — Study 3 template comparison

- **Spec:** 052-study3-template-comparison
- **Run date:** 2026-11-12
- **Result:** T1-T5, T7, T8 PASS; T6 UNAVAILABLE on the host (not a pass), covered by the successful Vercel deploy in T7

## Per criterion
| Criterion | Method | Result | Evidence |
|---|---|---|---|
| T1 B is deletion only | `diff cmp/<t>/a.md cmp/<t>/b.md` | PASS | t4: opening paragraph removed, closing sentence removed with the 参考 link kept as its own line; t6: opening and closing paragraphs removed; no other line differs |
| T2 C provenance | script over `gen/results_c.json` and `gen/results_v2.json` | PASS | both topics: `concise=false`, `practice_guard=true`, `gpt-6-luna`, one generation, brief equal to A's draft brief except the outline field |
| T3 C facts | manual read against brief, sources and A | PASS with notes | no invented version or result; no conflict with A. Notes: both C articles carry the code-inserted section 「確認方法 / この手順の確認方法は著者が未確認です。」; t4 C contains a paragraph advising how to arrange screenshots (the outline's 図解 heading leaked as writer advice). Kept as generated |
| T4 page fidelity | `render_cmp/check_pages.py` on a scratch copy | PASS | 16-19 PASS; shapes present and handled: headings, bullet and numbered lists, code fences, tables, links, bold |
| T5 no hint, layout | grep; 390 px container check; screenshot of 19 | PASS | only hit is 「簡略化すると」 in the body text of 17 and 19; 390/390 on all four; the five-column table wraps |
| T6 build | host `npm run build` in `frontend/` | UNAVAILABLE | exit 1: `Module not found: Can't resolve 'better-auth'` - the host `node_modules` predates the auth dependencies (they live in the Docker volume). Unrelated to the four static files; nothing installed. Deploy truth taken from T7 |
| T7 production | curl after push of 86d79f7 | PASS | live about 36 s after push, so the Vercel build succeeded; 16-19 return 200 with sha256 equal to the committed files; 13 and 15 unchanged (sha256 match); `/`, `/research`, `/slide`, `/library`, `/workspace` 200 |
| T8 form script | `node --check`; URL order | PASS | syntax ok; topic 1 = 13, 16, 17 (A, B, C); topic 2 = 18, 19, 15 (B, C, A) |

## Notes
- Lengths excluding whitespace and Markdown: t4 A 778 / B 648 / C 2945; t6 A 769 / B 637 / C 4512.
- Host run: `markdownify` (crawler-only dependency) is not installed on the host; the generation
  script stubs it at import time. The generation path never calls it. No package was installed.

## Gate (Phase 7)
- `/code-review` and `/security-review` not invoked: the diff is four static article pages and spec docs, with no script, request, secret or data flow (`grep -c "<script" 16-19.html` = 0). Reported as not run, not as passed.

## Failures & follow-up
- T6 could not run on the host under the no-Docker rule. Lesson L-048.
