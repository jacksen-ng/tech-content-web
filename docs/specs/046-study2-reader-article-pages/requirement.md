# Requirement — Study 2 reader article pages

- **Status:** approved (2026-10-16); implemented pending production check
- **Spec:** 046-study2-reader-article-pages

## Problem / why now
The study 2 pilot (reader evaluation) uses a Google Form in which every reader reads four
articles and rates each one. The articles were rendered to images for the form, but Google
Forms' image picker cannot be scripted and images make the text hard to read and impossible to
copy on a phone. The user asked for the four articles to live on the website as plain links that
the form can point to. The pilot runs in late October 2026, so the pages must be live before
recruiting starts.

## In scope
- Four static, unlisted HTML pages served by the frontend at `/r/1.html` to `/r/4.html`,
  one per form section (記事 1-4), each showing exactly one article as readable text.
- Content is the existing article Markdown, unchanged (titles included), rendered once to
  static HTML with the same converter used for the form images (marked 18.1.1).
- Each page is mobile-first, carries `noindex, nofollow`, has no site navigation, logo or other
  branding, and has no script.

## Out of scope
- Any change to the Next.js app routes, layout, navigation, homepage, sitemap or auth.
- Any new npm or PyPI dependency (no `remark-gfm`, no build-time Markdown step in the app).
- Editing, unifying or re-generating the article text or titles.
- Building or changing the Google Form itself (done by hand in the form editor).
- Any quality/engagement score or number on the pages (CLAUDE.md §6 and §8.1 untouched).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** four new files under `frontend/public/r/`. Next.js serves `public/` as-is,
  so no route, component or layout changes. No `middleware.ts`/`proxy.ts` exists and
  `next.config.ts` sets no headers, so nothing intercepts the paths (verified 2026-10-16).
  Pages are self-contained (inline CSS, no JS, no external requests).
- **Backend/API:** n/a. No backend call, no 5-agent loop change, no quality number.
- **Data/DB:** n/a. Article sources stay in the gitignored `output/study2/`; only the rendered
  HTML is committed. The articles contain no personal data or secrets.
- **Cross-cutting:** no new dependency (marked runs only in a local render step that is not part
  of the app build). Domain scope unchanged (AI-coding articles). The path `/r/` avoids the
  unanchored root `.gitignore` patterns (`build/`, `dist/`, `design_code`) per L-005. Rollout is
  the normal Vercel Git-integration deploy of `tech-content-frontend` on push to `main`
  (pre-approved by the user for this task: commit and push). Blast radius is limited to four
  new static URLs.

## Acceptance criteria
1. `/r/1.html` to `/r/4.html` each return 200 on production and show the article mapped in
   `output/study2/form_mapping.md` (記事 1 = topic 1 condition 3, 記事 2 = topic 2 condition 1,
   記事 3 = topic 1 condition 1, 記事 4 = topic 2 condition 3).
2. Each page's visible text matches its source Markdown: same title, headings, paragraphs, code
   blocks and (記事 4) table; nothing added except the page frame.
3. Each page has `<meta name="robots" content="noindex, nofollow">`, a viewport meta, no
   `<script>`, no external resource requests, and no site name, navigation or condition hint.
4. On a 390 px wide viewport the text is readable without horizontal page scroll; long code
   lines wrap inside the code block.
5. The frontend still builds and lints in the container, and existing public pages
   (`/`, `/research`, `/slide`, `/library`) still return 200 after deploy.

## Delegated decisions
- Format: static HTML in `frontend/public/` (user chose option a on 2026-10-16).
- URL: `/r/1.html` to `/r/4.html`, neutral names that reveal no condition (recommendation taken).
- `noindex, nofollow`, no navigation entry anywhere on the site (recommendation taken).
- The form links to these pages instead of embedding the images (recommendation taken).
- Article text and titles stay exactly as generated (recommendation taken).
- Commit and push to `main` when done (user's scoped advance approval for this task).

## Open questions
None.
