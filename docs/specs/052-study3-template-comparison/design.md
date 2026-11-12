# Design — Study 3 template comparison

User-facing copy stays Japanese; no emoji.

## Flows
One Google Form, one link. Profile questions -> topic 1 (three links 版X/版Y/版Z, then questions)
-> topic 2 (same) -> free comment. 「読んでいない」 on a topic's read check skips that topic.

## Layout & states
- Reader pages use the spec 049 page template unchanged. Static content only.
- Form questions are single-choice, checkbox and paragraph items only (no grids; phones truncate
  grid rows).

## Copy
- Pages: `<title>記事</title>`, no label. The form names versions only as 版X / 版Y / 版Z and never
  says which is the current template.
- Full form text lives in `output/study3/build_form_v2.gs`.

## Decided by user
- One form, one link, no grouping question (2026-11-12).
