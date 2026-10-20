# Requirement — Study 2 v2 reader pages

- **Status:** implemented (2026-10-20, 64440ac)
- **Spec:** 049-study2-v2-reader-pages

## Problem / why now
Study 2 was redone on 2026-10-20 with three conceptual topics. Each topic has one article
written with the system after spec 048 (`output/study2/v2/t*/system048_article.md`) and one
written by plain GPT-6 Luna with a one-sentence prompt (`gpt700_article.md`). Readers open
articles from Google Form links on their phones, so the six articles must be published as
static pages on the production site, the same way specs 046/047 published the first set.

## In scope
- Six static pages `frontend/public/r/7.html`-`12.html`, rendered from the six Markdown files
  with the same pipeline and page template as spec 047 (marked 18.1.1 in headless Chrome,
  `<title>記事</title>`, noindex, no number label, no hint of the writing method).
- Crossover mapping (same topic order in both forms):
  - Form A: 記事1 = 7 (t1 system), 記事2 = 8 (t2 GPT), 記事3 = 9 (t3 system)
  - Form B: 記事1 = 10 (t1 GPT), 記事2 = 11 (t2 system), 記事3 = 12 (t3 GPT)
- Title display: the plain-GPT articles open with `## <title>`; the first line of every article
  is rendered as the page H1 so both methods get the same title styling. Text is unchanged.
- A v2 copy of the render scripts under `output/study2/v2/render/` (gitignored), leaving the spec
  046/047 scripts untouched.

## Out of scope
- Deleting or changing `/r/1.html`-`6.html` (the superseded set). They stay published; the user
  closes the old forms.
- The Google Forms, comprehension questions and the form purpose statement (next task).
- Any app code; this is static content only.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** six new static files in `frontend/public/r/`; no component or route change.
- **Backend/API:** n/a.
- **Data/DB:** n/a.
- **Cross-cutting:** no dependency added (marked loaded from jsDelivr only at render time, as in
  spec 046). Deploy via the Vercel Git integration. Blast radius: six new public URLs.

## Acceptance criteria
1. `7.html`-`12.html` each carry their mapped article's title as H1, every heading, and every
   list item, with no extra text and no method hint.
2. The pages render readably at phone width (no horizontal scroll) and desktop.
3. After push, the six production URLs return 200 and match the committed files byte for byte;
   `/r/1.html`-`6.html` and the public pages still return 200.

## Delegated decisions
- New paths 7-12, old 1-6 kept (user answer a, 2026-10-20).
- First line rendered as H1 for every page (user answer a, 2026-10-20).

## Open questions
(none)
