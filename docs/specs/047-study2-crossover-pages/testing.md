# Testing — Study 2 crossover reader pages

## Slice 1 — Render six pages
- [ ] Each page matches its mapped source (h1, every heading, every code line) — verify via
      `check_pages.py` in `python:3.12-slim`.
- [ ] No 「記事 」 label element, `<title>記事</title>`, robots and viewport meta present, no
      `<script`, ` src=`, `<link` — verify via `grep -c` on the six files.

## Slice 2 — Verify and ship
- [ ] No horizontal scroll at 390 px for `5.html` and `6.html` (1-4 unchanged in layout) —
      verify via headless Chrome 390 px iframe probe as in spec 046.
- [ ] Frontend build passes — verify via `npm run build` in `node:24-slim` with the
      `tcw-auth042-node-modules` volume on a scratch copy of `frontend/`.
- [ ] After push, `/r/1.html`-`/r/6.html` return 200 `text/html` and are byte-identical to the
      committed files — verify via `curl` and `cmp`.
- [ ] `/`, `/research`, `/slide`, `/library` return 200 — verify via `curl`.
