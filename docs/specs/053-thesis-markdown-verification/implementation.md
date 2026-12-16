# Implementation — 053

- `frontend/components/output/ArticleMarkdown.tsx` (new): ReactMarkdown + remark-gfm, `table`
  wrapped in `.markdown-table-wrap`. Used by `OutputEditor` and `DraftPreview`.
- `frontend/app/globals.css`: three-line table rules scoped to `.markdown-body .markdown-table-wrap`.
- `frontend/lib/types.ts`: `PhaseMeta.notices?: string[]`; `OutputEditor` shows the latest
  content-done notices.
- `backend/agents/prompts.py`: practice rules outrank length/shape, exact heading, no omission for
  length, 「想定される出力」 wording without an author result; concise rules count 確認方法 inside
  three points and keep it under the 700-char limit; concise user template item 3.
- `backend/agents/workflow.py`: outline prompt names the exact heading and counts it in three;
  static concise outline replaces the third point with `## 確認方法` when a method exists.
- `backend/agents/content_agent.py`: `normalize_verification_heading`, `article_shape_issues`,
  `insert_verification_section`, `visible_body_chars`, `_enforce_verification_section`
  (`MAX_SHAPE_RETRIES = 1`), `generate_article(notices=...)`.
- `backend/agents/main_agent.py`: passes a notice list and adds it to the content-done phase meta.
