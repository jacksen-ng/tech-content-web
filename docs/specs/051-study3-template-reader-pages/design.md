# Design — Study 3 template reader pages

User-facing copy stays Japanese; no emoji.

## Flows
Google Form section -> link to `/r/<n>.html` -> reader reads on phone -> returns to the form.

## Layout & states
- The spec 049 page template unchanged (680 px max width, 16 px side padding, first line as H1).
- Static content only; no loading, empty or error states.

## Copy
- `<title>記事</title>`; no visible label, number or method name.
- The form explains the template to readers with a fixed description of its four parts
  (冒頭の要点 / 要点の節 / 確認方法 / 結び) and lists each article's actual section headings,
  written in `output/study3/form_ja.md`.

## Decided by user
- One form, all articles written with the system template (2026-11-12).
