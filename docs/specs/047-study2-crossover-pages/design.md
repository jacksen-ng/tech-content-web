# Design — Study 2 crossover reader pages

## Flows
Reader opens their group's Google Form → section 記事 N links to one `/r/*.html` page → reads →
returns to the form, answers two comprehension questions and the ratings.

## Layout & states
Same frame as spec 046 (one column, `max-width: 680px`, 16 px side padding, light theme, wrapped
code blocks, bordered tables), with one change: the small 「記事 N」 label above the article is
removed. The article `h1` is the first thing on the page.

## Copy
- `<title>`: 「記事」 on all six pages.
- Article body: unchanged Markdown from `output/study2/` per `form_mapping.md`.
- No other copy.

## Decided by user
- Crossover design with two forms, three articles per reader, two comprehension questions per
  article (2026-10-19).
