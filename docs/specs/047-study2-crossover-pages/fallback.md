# Fallback — Study 2 crossover reader pages

## Blast radius
Six static URLs under `/r/`. No route, component, API or auth change. Worst case: a page renders
badly or the deploy fails and readers cannot open an article.

## Detection
- `curl` on `/r/1.html`-`/r/6.html` is non-200 or differs from the committed file.
- The Vercel deployment is not Ready, or existing public pages stop returning 200.
- A pilot reader reports a wrong or unreadable article.

## Rollback procedure
1. Wrong content: fix the render script, regenerate, commit and push again (needs the task's
   commit/push approval).
2. Broken deploy: promote the previous Ready production deployment of `tech-content-frontend` in
   the Vercel dashboard, then revert the spec 047 commit (a new git action; ask first).
3. Pages must disappear: removing files is a delete and needs per-action approval.

## Verified
- [ ] procedure actually executed or rehearsed at least once
