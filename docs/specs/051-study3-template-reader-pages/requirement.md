# Requirement — Study 3 template reader pages

- **Status:** approved, round 2 in progress (round 1 implemented 2026-11-12, 699218a)
- **Spec:** 051-study3-template-reader-pages

## Problem / why now
The advisor accepted the study 2 v2 result (no difference from plain GPT) for the thesis and asked
what the next experiment will clarify about the system's own value, in particular whether current
LLMs still need several prompt templates or whether selecting only the needed parts is enough.
The user chose a single-form reader evaluation of the system's current article template: every
article in the form is written by the system, and readers rate the article, each section, and
what to add or remove. No no-template control is included, so the study can show which template
parts readers find useful, not that the template beats no template.

## In scope
- Generate three articles with the production code path of the `generate_new` workflow
  (brief_suggest -> outline -> draft, concise mode of spec 048, practice guard of spec 044),
  run locally from the current `main` with the production model `gpt-6-luna`, `web_search=true`,
  no publisher, no user profile, as `/workspace` sends them.
- Three topics from the user's own work in this repo, one per content type:
  - t1 チュートリアル: Claude Code に CLAUDE.md でプロジェクトのルールを伝える
  - t2 トラブルシュート: ローカルでは表示されるのに、デプロイ後だけページが 404 になるときの切り分け
  - t3 技術ブログ: AI に実装させる前に仕様書を書く：spec 駆動の進め方
- Brief: title as topic, explicit content_type, the first AI candidate for key_message and every
  other non-author field (as in study 2 v2), and the five author-only practice fields filled with
  text the user confirmed as true (`output/study3/briefs.md`).
- Publish the three articles as static reader pages `frontend/public/r/13.html`-`15.html` with
  the spec 049 page template.
- Delete the superseded reader pages `frontend/public/r/1.html`-`12.html` (user approved the
  deletion on 2026-11-12).
- Deliver the full Japanese Google Form content (intro, per-article questions, options) as
  `output/study3/form_ja.md` (gitignored) and in chat; the user builds the form.

## Round 2 (user decision, 2026-11-12)
The round 1 topics were too technical for the seminar readers. The user approved three less
technical topics inside the AI coding vertical, generated the same way into `output/study3/t4..t6/`:
- t4 技術ブログ (news explainer, Google Developers Blog 2026-11-09 post in the corpus):
  プロンプトだけで地図アプリが作れる？Google AI Studio の新機能をやさしく解説
- t5 学習メモ (the user's own experience; practice fields confirmed by the user before publishing):
  卒業研究のアプリを AI と一緒に作って分かった3つのこと
- t6 比較記事: AI にアプリを作ってもらう3つの方法：チャット・ブラウザのツール・コーディングエージェント
t4 and t6 carry no author practice fields (the user had no hands-on result to report; same as
「未確認のまま進む」). Publishing waits for the user to read the articles; replacing `/r/13-15` in
place needs the user's overwrite approval. The template is unchanged; the form's template description
marks 確認方法 as present only in articles with steps, and Q9's link option names source and date.

## Out of scope
- Any change to backend or frontend app code, prompts, or templates.
- A no-template or plain-GPT condition.
- Building the Google Form, recruiting, and analysis (later tasks).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** three new static files and twelve deleted static files in `frontend/public/r/`;
  no component or route change. Nothing in the app links to `/r/*` (grep of `frontend/app`,
  `frontend/components`).
- **Backend/API:** n/a (read-only use of the existing pipeline from a local container).
- **Data/DB:** n/a. Generation inputs and outputs stay in gitignored `output/study3/`.
- **Cross-cutting:** no dependency. Uses the local `.env` OpenAI, Serper and R2 credentials
  through `docker compose`; keys are never printed. Cost: a handful of GPT-6 Luna calls. Old
  `/r/1-12` URLs will 404 after deploy; their surveys are closed and the files stay in git history
  and in `output/study2/`. Blast radius: public static pages only.

## Acceptance criteria
1. Each article is produced by the unmodified pipeline; the run log records the brief, outline and
   output, and the author-only fields equal the user-confirmed text.
2. No article states a version, result or verification that is not in its brief or evidence.
3. `/r/13.html`-`15.html` carry their article exactly (title as H1), with no method hint, and
   render without horizontal scroll at 390 px.
4. After deploy, 13-15 return 200 and match the committed bytes; 1-12 return 404; `/`, `/research`,
   `/slide`, `/library` return 200.
5. `form_ja.md` maps each form section to its page URL and lists every question with its options.

## Delegated decisions
- Template: the current concise system template, unchanged (user 1a, 2026-11-12).
- Topics from the user's real work with confirmed practice info (user 2a, 2026-11-12).
- Local generation from `main` (user 3a, 2026-11-12).
- Page numbers 13-15, so old links cannot be confused with the new set.

## Open questions
(none)
