# Design — Study 2 v2 reader pages

User-facing copy stays Japanese; no emoji.

## Flows
Form section link → `/r/<n>.html` opens in the phone browser → reader scrolls the article → returns
to the form. No navigation, no header, no footer.

## Layout & states
- The spec 047 page template unchanged: white page, 680 px max width, 16 px side padding,
  16.5 px body text, H1 24 px, H2 20 px with a hairline underline.
- Every article's first line renders as H1. The plain-GPT articles were written with `## <title>`,
  which would otherwise render as a smaller H2 title than the system articles get.
- Static content only; no loading, empty or error states.

## Copy
- `<title>記事</title>` on every page; no visible label, number or method name.

## Decided by user
- Page numbers 7-12, old 1-6 kept (1a, 2026-10-20).
- First line rendered as H1 on every page (2a, 2026-10-20).
