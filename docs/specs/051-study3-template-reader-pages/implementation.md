# Implementation — Study 3 template reader pages

- **Status:** implemented (round 1 699218a, round 2 f0c03c2, 2026-11-12)
- **Spec:** 051-study3-template-reader-pages
- **Branch:** none; commit to `main` as in specs 046-050. The user approved commit and push for
  this task on 2026-11-12.
- **Domain skills:** tcw-backend (read-only pipeline use), tcw-frontend (static files).

## Slice 1 — Generate three articles
- Write `output/study3/briefs.md` (practice fields, user-confirmed) and
  `output/study3/gen/generate.py` (gitignored, outside every bind mount; L-042).
- Pipe the script into `docker compose run --rm -T backend python -`; it builds `MainAgent` via
  `api.deps.main_agent_dep()` and calls `stream()` for brief_suggest, outline and draft exactly as
  `/workspace` does, then writes `output/study3/t<n>/{brief.json,outline.txt,article.md,run.log}`.

## Slice 2 — Reader pages and old-page removal
- Copy the spec 049 render scripts to `output/study3/render/`, map 13/14/15 to t1/t2/t3, render
  with headless Chrome, check, write into `frontend/public/r/`.
- Delete `frontend/public/r/1.html`-`12.html` with `git rm` (approved).
- Frontend build in `node:24-slim` on a scratch copy, then commit and push (approved).

## Slice 3 — Form content
- Write `output/study3/form_ja.md` with the intro, the per-article blocks using each article's
  real headings, and the closing questions.

## Authorized Tier-2 actions
Create files under `output/study3/`; run containers and headless Chrome; create 13-15; edit this
spec. Deleting 1-12 is approved by the user for this task only. Commit and push approved for this
task only.

## Deviation log
- T3: t2 is 834 characters with code (739 prose), over the 750 bound; kept as generated because the study evaluates unmodified system output.
- T4: checker updated to skip fence lines (fence info strings and `#` comments inside code were miscounted).
- Round 2: topics replaced by user decision (requirement.md, Round 2); `generate.py` reused unchanged with `gen/spec_v2.json`.
