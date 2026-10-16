# Testing — Study 2 reader article pages

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Render the four pages
- [ ] Each of `1.html`-`4.html` comes from the source mapped in `form_mapping.md` — verify via a
      script that extracts the page text and checks that every heading and every code line of
      the source Markdown appears in the matching page and that the `h1` equals the source title.
- [ ] Each page has the robots `noindex, nofollow` meta and a viewport meta, and contains no
      `<script`, no `http` `src`/`href` resource and no `tech-content` / site name — verify via
      `grep` on the four files.
- [ ] `4.html` renders the topic 2 condition 3 table as an HTML `<table>` — verify via `grep`.

## Slice 2 — Verify and ship
- [ ] Mobile layout: at a 390 px viewport there is no horizontal page scroll and long code lines
      wrap — verify via headless Chrome screenshot at 390 px of each page plus
      `document.documentElement.scrollWidth <= 390` from `--dump-dom` with an inline probe, or the
      Chrome extension on the deployed page.
- [ ] Frontend build and lint pass — verify via `npm run build` and `npm run lint` in a
      `node:24-slim` container with the `tcw-auth042-node-modules` volume (pre-existing lint
      errors in `app/workspace/page.tsx` recorded, not new).
- [ ] The new files are tracked by git, not ignored — verify via `git status --short` and
      `git check-ignore -v frontend/public/r/1.html` (expect no match).
- [ ] After push, the Vercel production deployment is Ready and `/r/1.html`-`/r/4.html` return 200
      with `content-type: text/html` — verify via `curl -sI` on the production URLs.
- [ ] Existing public pages still return 200 — verify via `curl -s -o /dev/null -w "%{http_code}"`
      on `/`, `/research`, `/slide`, `/library`.
