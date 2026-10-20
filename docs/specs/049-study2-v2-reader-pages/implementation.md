# Implementation — Study 2 v2 reader pages

- **Status:** implemented (2026-10-20, 64440ac)
- **Spec:** 049-study2-v2-reader-pages
- **Branch:** none; commit to `main` as in specs 046/047, only with the user's approval for this task.
- **Domain skill:** tcw-frontend (static files only).

## Slice 1 — Render and ship six pages
- Copy `output/study2/render/{build_html,build_pages,check_pages}.py` to `output/study2/v2/render/`
  and point them at the v2 mapping (7-12). `build_html.py` rewrites a leading `## ` on the first
  line to `# ` before handing the Markdown to marked.
- Render with headless Chrome `--dump-dom` into `v2/render/dom/`, wrap with `build_pages.py`
  into a scratch directory, run `check_pages.py` there, then write into `frontend/public/r/`.
- Production build of the frontend in `node:24-slim` with `tcw-auth042-node-modules` on a scratch
  copy (as spec 047).
- Commit the six pages and this spec, push, poll production, compare bytes.

## Authorized Tier-2 actions
Create `output/study2/v2/render/**` and the six new files in `frontend/public/r/`; run headless
Chrome and containers; edit this spec's docs. No deletes; old pages untouched. Commit and push
only with the user's approval for this task.

## Deviation log
(empty)
