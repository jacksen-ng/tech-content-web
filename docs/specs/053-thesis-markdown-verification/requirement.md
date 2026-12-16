# Requirement — thesis 4.7 demo fixes: GFM tables and the exact 確認方法 section

- **Status:** approved
- **Spec:** 053-thesis-markdown-verification

## Problem / why now
The advisor's review of thesis section 4.7 (2026-12) found two defects in the shown execution
example: (1) Markdown tables in the article preview render as raw `| a | b |` text, and (2) a
generated article that contains steps/commands has no section titled 「確認方法」 even though the
design (thesis table 4.3, spec 044/048) requires one; the verification content appears under a
paraphrased heading such as 「入力例で説明を確かめる」. The author needs both fixed and re-verified
to update thesis chapters 4 and 6.

## In scope
- Frontend article preview renders GFM tables (remark-gfm) with a three-line table style.
- Backend generate_new prompts resolve the priority conflict between the practice-info rules and
  the concise rules; 確認方法 counts inside the three key points.
- Post-generation check for procedural concise articles: exact `## 確認方法` heading, bounded
  corrective regeneration, brief-only fallback, user-facing notices.

## Out of scope
- Past experiment articles, survey data, old prompt records (git history / thesis listings),
  thesis statistics, study pages.
- improve_existing workflow, non-concise generation, UI redesign, raw HTML in Markdown.
- Screenshots (the author takes them himself, 2026-12-16).

## Impact map
- **Frontend/UX:** OutputEditor / DraftPreview use a shared `ArticleMarkdown` (remark-gfm, table
  wrapper for overflow). Three-line table CSS in `globals.css`. A notice row above the editor when
  the content phase reports notices.
- **Backend/API:** `PRACTICE_INFO_RULES`, `CONCISE_ARTICLE_RULES`, concise user template, outline
  prompt and static concise outline. `ContentAgent.generate_article` gains `notices` out-param and
  a shape check. SSE stays additive: `phase` content-done `meta.notices` (optional).
- **Data/DB:** n/a.
- **Cross-cutting:** new dependency remark-gfm 4.0.1 (remarkjs org, named by the user). No quality
  numbers added. Domain unchanged.

## Acceptance criteria
1. A GFM table in the preview renders as `<table>` with right-aligned numeric columns, header,
   no vertical borders, no overflow of the article column; code, lists, links unchanged; raw HTML
   still escaped.
2. Procedural concise articles end with an exact `## 確認方法` section counted inside three points.
3. A missing section triggers at most one corrective regeneration; if still missing, a section is
   inserted from the brief only (method + actual result verbatim, or the unverified notice) and the
   user sees a notice.
4. Conceptual articles get no forced section and no retry.
5. Nothing is deleted to meet length or shape; over-length and too-many-sections are reported as
   notices.
6. No topic-specific literals (Python, sample.py, 300) in the check.

## Delegated decisions
- Branch: the session's assigned branch `claude/project-thread-0xkyn7` instead of the suggested
  `fix/thesis-markdown-verification` (session push rule).
- Merge to main and watch the Vercel deploy after checks pass (user, 2026-12-16 12:07 JST).

## Open questions
