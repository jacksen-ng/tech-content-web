# Design — Study 2 reader article pages

## Flows
Reader opens the Google Form → section 記事 N shows a link → the link opens `/r/N.html` in a
new tab → the reader reads the article → returns to the form and rates it.

## Layout & states
- One column, `max-width: 680px`, centered, 16 px side padding on phones.
- White background, dark text, system Japanese sans-serif, body 16-17 px, line height 1.8.
- A small neutral label above the article: 「記事 N」, so the reader can confirm they opened the
  right one. No logo, site name, navigation, footer or link back to the site.
- Headings: `h1` 24 px, `h2` 20 px with a thin bottom rule. Inline code on a light grey chip.
  Code blocks: light grey box, monospace 13-14 px, `white-space: pre-wrap` so long lines wrap
  inside the box. Blockquote with a left rule. Table full width with cell borders.
- Static page: no loading, empty or error states. A wrong path returns the site's normal 404.
- Light theme only, matching how the articles look on Qiita; no dark-mode switch.

## Copy
- Page `<title>` and the label: 「記事 1」 to 「記事 4」.
- Article body: unchanged Japanese Markdown from `output/study2/` per `form_mapping.md`.
- No other copy is added.

## Decided by user
- Static HTML pages linked from the form (option a, 2026-10-16).
- Neutral, unbranded pages so readers cannot tell which condition produced an article
  (delegated recommendation).
