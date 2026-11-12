# Implementation — Study 3 template comparison

- **Status:** implemented (2026-11-12, 86d79f7)
- **Spec:** 052-study3-template-comparison
- **Branch:** none; commit to `main` as in specs 046-051, only with the user's approval for this task.
- **Domain skills:** tcw-backend (read-only generation), tcw-frontend (static files).

## Slice 1 — Six articles
- `output/study3/gen/make_b.py`: derive B from `t4/article.md` and `t6/article.md`.
- `output/study3/gen/generate_c.py`: run on the host from `backend/`, load the repo `.env` into the
  process, gather evidence as `_workflow_evidence` does, call `generate_article` once per topic.
- Outputs: `output/study3/cmp/{t4,t6}/{a,b,c}.md` plus `gen/results_c.json`.

## Slice 2 — Reader pages
- Render 16-19 with the spec 051 scripts (copy under `output/study3/render_cmp/`), check, write into
  `frontend/public/r/`, host build check, commit and push after approval.

## Slice 3 — Form script
- `output/study3/build_form_v2.gs`, syntax-checked with host `node --check`.

## Authorized Tier-2 actions
Create files under `output/study3/`; run host Python/Node and headless Chrome; create pages 16-19;
edit this spec. No deletes. Commit and push only with the user's approval for this task.

## Deviation log
- Host run without Docker: `markdownify` is missing on the host, so `generate_c.py` registers an import-time stub for it (crawler-only; never called by generation). No install.
