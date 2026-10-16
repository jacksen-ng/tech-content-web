# Implementation — Study 2 reader article pages

- **Proposed branch:** none; commit directly to `main` as in recent specs. The user granted scoped
  advance approval on 2026-10-16 for commit and push in this task.

## Slices
1. **Render the four pages** → `frontend/public/r/1.html` to `4.html` → tcw-frontend.
   - Reuse the local render pages in `output/study2/render/` (marked 18.1.1 already converts the
     Markdown in headless Chrome). Use headless Chrome `--dump-dom` to capture the converted
     article HTML, then a stdlib-only Python script run in `python:3.12-slim` wraps it in the
     static page frame from design.md (inline CSS, robots and viewport meta, 「記事 N」 label,
     no script).
   - The render script stays in the gitignored `output/study2/render/` with the study material;
     only the four HTML files are committed.
2. **Verify and ship** → container build and lint of `frontend/`, local serve check, commit the
   spec and the four files, push to `main`, confirm the Vercel production deploy and the URLs.

## Authorized Tier-2 actions
- Create `frontend/public/r/` and the four HTML files.
- Create and edit the render script and intermediate files under `output/study2/render/`.
- Run headless Chrome and Docker containers for rendering, build, lint and a local static serve.
- Edit this spec's docs and `testresults.md`.
- Commit (spec 046 docs + `frontend/public/r/*.html` only; the pre-existing unrelated working-tree
  changes `LESSONS.md` x2 and `backend/probe_models.py` stay out) and push to `main`.
- No deletes.

## Deviation log
