# Test results — 021-research-positioning-section

- **Spec:** 021-research-positioning-section
- **Run:** 2026-07-17 (local containerized, pre-push)

## Slice 1 — local

| # | Criterion | Method | Result | Evidence |
|---|---|---|---|---|
| 1 | Container build passes | `docker compose up -d --build frontend` | PASS | image built, tcw-frontend recreated and started |
| 2 | Section renders with approved copy/placement | Browser `localhost:3000/research` | PASS | 03 研究の位置付け between 02 and 04; lead + three-condition grid + four contrast rows + source note all render (screenshot) |
| 3 | Numbering sequential 01–09 | `curl` SSR HTML, extract `<span>NN</span><h2>` pairs | PASS | 01 背景 … 03 位置付け … 09 参考文献, no gap/duplicate |
| 4 | Number-free copy | grep new const blocks (lines 12–47) for digits | PASS | zero matches |
| 5 | Tracked files (L-005) | `git status --porcelain frontend/` | PASS | ` M frontend/components/research/ResearchPage.tsx`, no untracked files |

## Slice 1 — deployed

- **Run:** 2026-07-17 (post-push, commit 15a8f32)

| # | Criterion | Method | Result | Evidence |
|---|---|---|---|---|
| 6 | Deploy workflow green | `gh run watch 29552990940` | PASS | "Deploy frontend to Cloud Run" completed success, 2m17s |
| 7 | Production renders the section | `curl` SSR extract + browser check on the Cloud Run URL | PASS | numbering 01–09 sequential; 03 研究の位置付け renders lead, grid, contrast rows, source note |
