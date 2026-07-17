# Test results — 020-research-route-gitignore-fix

- **Spec:** 020-research-route-gitignore-fix
- **Run:** 2026-07-17 (local, pre-push)

## Slice 1 — gitignore semantics

| # | Criterion | Method | Result | Evidence |
|---|---|---|---|---|
| 1 | Frontend research files no longer ignored | `git check-ignore frontend/app/research/page.tsx frontend/components/research/ResearchPage.tsx` | PASS | empty output, exit 1 |
| 2 | Root research data stays ignored | `git check-ignore research/README.md` | PASS | listed, exit 0 |
| 3 | Qiita data stays ignored | `git check-ignore qiita-ai-coding-analysis/data/features.csv` | PASS | listed, exit 0 |
| 4 | `docs/research/**` unaffected | `git status --porcelain docs/research` | PASS | no output (still tracked, no changes) |

Additional observation: `git status -uall` now shows the two frontend research files as untracked,
ready to be added (previously invisible to git entirely).

## Slice 2 — deployed route

- **Run:** 2026-07-17 (post-push, commit adfb11f)

| # | Criterion | Method | Result | Evidence |
|---|---|---|---|---|
| 1 | Deploy workflow green | `gh run watch 29551946434` | PASS | "Deploy frontend to Cloud Run" completed success, 2m17s |
| 2 | `/research` renders on production | Browser (Chrome) on the Cloud Run URL | PASS | Hero (卒業研究 eyebrow + thesis title + lead + clarification) renders; sections 研究の背景 / 研究目的と問い (RQ 1–3) reveal on scroll at full opacity |
| 3 | Homepage 研究について navigates without 404 | Browser click from `/` | PASS | Client navigation lands on `/research`, nav pill shows current state |
