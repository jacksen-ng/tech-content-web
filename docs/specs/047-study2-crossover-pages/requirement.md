# Requirement — Study 2 crossover reader pages

- **Status:** implemented (2026-10-19, 31caf03)
- **Spec:** 047-study2-crossover-pages

## Problem / why now
The advisor reviewed the study 2 pilot on 2026-10-19: too few articles, possible order effects,
and only subjective ratings. The user changed the design to a crossover: three topics, each
written once by the system and once by plain GPT-6 Luna (six articles); two groups of readers
(two Google Forms), each reading one article per topic, with two comprehension questions per
article. Spec 046 published four pages; topic 3 adds two more, and the 「記事 N」 label on the
pages no longer matches the form numbering, because a page can be 記事 1 in one form and 記事 3
in the other.

## In scope
- Two new static pages `/r/5.html` (topic 3, system) and `/r/6.html` (topic 3, plain GPT),
  rendered exactly like spec 046 pages.
- Regenerate `/r/1.html`-`/r/4.html` with a neutral frame: the 「記事 N」 label is removed and the
  `<title>` becomes 「記事」, so no page shows a number that conflicts with the form.
- Article text unchanged from `output/study2/t*/` (titles included).

## Out of scope
- Any Next.js route, component, layout, navigation or auth change; any new dependency.
- Editing or regenerating article text.
- The Google Forms themselves (edited by hand in the form editor, not part of the repo).
- Any quality or engagement number on the pages.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** six files under `frontend/public/r/` (two new, four regenerated). No route or
  component change; nothing intercepts `/r/` (verified for spec 046).
- **Backend/API:** n/a. Topic 3 system article was produced through the normal production
  `/workspace` flow; no backend change.
- **Data/DB:** n/a. Sources stay in gitignored `output/study2/`.
- **Cross-cutting:** no new dependency; marked runs only in the local render step. Domain scope
  unchanged (AI-coding articles). Path `/r/` is already tracked (L-005 checked in spec 046).
  Rollout is the normal Vercel Git-integration deploy on push to `main`.

## Acceptance criteria
1. `/r/1.html`-`/r/6.html` return 200 on production and show the articles mapped in
   `output/study2/form_mapping.md` (5 = topic 3 system, 6 = topic 3 plain GPT; 1-4 unchanged).
2. Each page's text matches its source Markdown (title, headings, code lines).
3. No page shows a 「記事 N」 label; every `<title>` is 「記事」; robots `noindex, nofollow`,
   viewport meta, no script, no external resource, no site name.
4. At 390 px there is no horizontal page scroll.
5. Frontend still builds in the container; `/`, `/research`, `/slide`, `/library` return 200.

## Delegated decisions
- Page numbers 5 = system, 6 = plain GPT for topic 3 (neutral; readers never see the number).
- Remove the page label rather than renumber pages per form (one page serves both forms).

## Open questions
None.
