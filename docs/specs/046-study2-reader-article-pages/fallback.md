# Fallback — Study 2 reader article pages

## Blast radius
Four new static URLs under `/r/`. No existing route, component, API or auth path changes. Worst
case: a page renders badly or the deploy fails, and pilot readers cannot open an article; the rest
of the site is unaffected unless the deploy itself fails.

## Detection
- `curl -sI` on `/r/1.html`-`/r/4.html` returns non-200, or the text differs from the source.
- The Vercel deployment for the push is not Ready, or existing public pages stop returning 200.
- A pilot reader reports an unreadable or wrong article.

## Rollback procedure
1. If only the content is wrong: fix the render script, regenerate the files, commit and push
   again (covered by this task's scoped approval while the task is open).
2. If the deploy breaks the site: promote the previous Ready production deployment of
   `tech-content-frontend` in the Vercel dashboard (instant rollback), then revert the spec 046
   commit. A revert is a new git action and needs the user's approval when executed.
3. If the pages must disappear: removing `frontend/public/r/` is a delete and needs the user's
   per-action approval; meanwhile the form can fall back to the rendered images in
   `output/study2/render/`.

## Verified
- [ ] procedure actually executed or rehearsed at least once
