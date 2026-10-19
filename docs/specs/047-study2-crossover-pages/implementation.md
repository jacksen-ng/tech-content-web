# Implementation — Study 2 crossover reader pages

- **Proposed branch:** none; commit directly to `main` as in spec 046, only after the user grants
  commit and push for this task.

## Slices
1. **Render six pages** → `frontend/public/r/1.html`-`6.html` → tcw-frontend.
   - Extend `output/study2/render/build_html.py` with article5 (`t3/cond3_article.md`) and
     article6 (`t3/cond1_article.md`); dump the converted DOM with headless Chrome.
   - Update `build_pages.py` to drop the label, set the title to 「記事」 and write pages 1-6;
     update `check_pages.py` mapping to six pages.
2. **Verify and ship** → container build, checks, commit spec 047 + the six files, push to
   `main`, confirm production URLs.

## Authorized Tier-2 actions
- Edit the render scripts and intermediate files under `output/study2/render/`.
- Overwrite `frontend/public/r/1.html`-`4.html` (regenerated content of files this project
  generated in spec 046) and create `5.html`, `6.html`.
- Run headless Chrome and Docker containers for rendering and build.
- Edit this spec's docs and `testresults.md`.
- Commit and push only when the user approves them for this task. No deletes.

## Deviation log
