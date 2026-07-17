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

Pending: requires the approved push and the CI deploy to complete. Results appended after deploy.
