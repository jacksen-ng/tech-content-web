# Requirement — Concise, key-message-first articles in the new-article flow

- **Status:** implemented (2026-10-20, b60b63a)
- **Spec:** 048-concise-key-message-articles

## Problem / why now
The study 2 pilot (2026-10-19) showed a reader preferring the plain GPT article: the system's
articles were long and dense. A re-run on 2026-10-20 confirmed it. For the topic
「AIにアプリを作ってもらう前に、何を決めておくべきか？」 the system wrote 4,818 characters with 10 H2
sections, H3 subsections, 5 code blocks (a spec-memo template and a filled example repeating the same
headings) and a forced 「確認方法 / この手順の確認方法は著者が未確認です。」 section, where plain GPT-6 Luna
wrote 2,544 characters with no code. The causes are in the prompts, not the model:
- `CONTENT_GENERATION_SYSTEM_PROMPT` passes the corpus average body length and H2 count, and
  `ENGAGEMENT_LEVERS_BLOCK` asks for 「十分な深さ」 and says 「記事が長いほど明確な章立てが効きます」.
- `CONTENT_GENERATION_USER_TEMPLATE` asks for 「適切なコード例」.
- `outline_support_prompt` uses tutorial and troubleshooting section templates and always requires a
  確認方法 heading; `ensure_unverified_notice` always inserts the notice for `generate_new`.
- The brief-suggestion call also returns an `outline`, which the frontend sends back as a default, so
  the outline step skips its own LLM call and shows the static 改善ポイント text.

The new study topics are conceptual (planning, one-shot versus iterative development, keeping
control of AI-built apps). The author's direction: shorter articles, "少而精" — not by compressing a
long draft afterwards, but by deciding up front, with the user, the single thing the article must
convey and the 2-3 points that serve it, so a short article (about 700 characters) still has quality
and the reader always knows what they are reading.

## In scope
- A new optional brief field `key_message` (UI label 一番伝えたいこと) for `generate_new`. The brief
  suggestion returns up to 3 candidates; the user picks one, edits it, or writes their own.
- The outline is built around the key message: at most 3 points, each with a one-sentence takeaway,
  plus a short 「今回は扱わないこと」 line. When `key_message` is empty, the outline step chooses one
  itself and states it.
- The brief suggestion stops pre-filling `outline`, so the outline is always generated after the key
  message is known.
- A concise generation mode for `generate_new` (including regeneration with feedback): a target of
  about 700 characters (600 前後、700 を超えない), at most 3 H2 sections plus a one-to-three-sentence
  close, no H3 unless unavoidable, an opening of 1-2 sentences that states what the article covers
  and what the reader can do after, each section opening with its conclusion, one concrete example
  per point, and nothing repeated.
- Code blocks only when the topic needs commands or code; conceptual topics use short prose or
  lists.
- The 確認方法 section and the unverified notice are required only when the article contains a
  procedure (a fenced code block). The spec 044 no-fabrication rules (no invented environment,
  versions, results or "I confirmed" claims) stay in force for every `generate_new` article.
- The outline confirmation card shows the key message.

## Out of scope
- The `improve_existing` flow and chat-mode drafts: unchanged (shortening a pasted 3,000-character
  draft to 700 would discard the author's content).
- Post-generation compression, truncation, or retry loops on length. Length is planned upstream,
  not cut downstream; it is measured only for verification.
- A user-facing length selector.
- Changes to the corpus statistics, analyzer, crawler or style sidecars.
- The study 2 materials themselves (re-generating articles, the Google Forms, the plain-GPT prompt).
  They follow after this spec ships and are tracked outside the repo.
- Any numeric quality or engagement surface (CLAUDE.md §6, §8.1 untouched).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** `frontend/components/workflow/WorkflowPanel.tsx` `BriefFields` gains a
  `CandidateField` 一番伝えたいこと directly under トピック, non-compact mode only, chips from
  `briefSuggestions.key_messages`. `frontend/lib/types.ts`: `ArticleBrief.key_message`,
  `BriefSuggestions.key_messages`. `withSuggestedDefaults` already lets user input win over suggested
  defaults; it now never receives a suggested `outline`. `PromptProposalCard` shows a 伝えたいこと
  row. See design.md.
- **Backend/API:** `backend/api/schemas/chat.py` `ArticleBrief.key_message: str | None`
  (max 300), additive. `backend/agents/workflow.py`: label, `brief_context`, suggestion schema
  (`key_messages` list, `article_brief.key_message`; `outline` removed from the suggestion schema and
  merge), suggestion prompt, `outline_support_prompt` rewritten for the concise shape, static
  `outline_from_brief` concise variant for `generate_new`, `proposal_payload` carries the key
  message. `backend/agents/content_agent.py` / `prompts.py`: a `concise` keyword on
  `generate_article`; when true, a `CONCISE_ARTICLE_RULES` block goes into the system and user
  prompts with explicit precedence over the analysis data, publisher, playbook, style and engagement
  blocks (L-040), the engagement block is swapped for a variant without the depth/length lines, and
  the user template drops 「適切なコード例」. `ensure_unverified_notice` runs only when the article
  has a fenced code block. `PRACTICE_INFO_RULES` changes 「必ず「確認方法」の節」 to "when the article
  contains steps or commands". `MainAgent._generate_workflow_article` passes
  `concise=workflow == "generate_new"`. SSE events unchanged. 5-agent loop, grounding, tools and
  providers untouched.
- **Data/DB:** n/a.
- **Cross-cutting:** no new dependency; domain scope unchanged; no secrets. Deploy via the Vercel Git
  integration (both projects). Blast radius: `generate_new` brief suggestions, outlines and articles
  on `/workspace`. Live verification costs roughly 10-15 generation calls.

## Acceptance criteria
1. `key_message` round-trips through `/chat/stream`; requests without it behave as before.
2. Brief suggestions return up to 3 `key_messages` and never return or merge an `outline`.
3. The outline prompt asks for at most 3 points built around the key message (or a stated one when
   empty), each with a takeaway, plus 今回は扱わないこと; it no longer requires a 確認方法 heading
   unconditionally. The static fallback outline for `generate_new` has at most 3 point headings.
4. Concise rules reach both prompts for `generate_new` only; chat mode and `improve_existing` prompts
   are byte-identical to before for the same inputs.
5. Live: across the three study topics (two runs each, `key_message` set from the first suggestion),
   at least 5 of 6 articles are at most 700 visible characters and none exceeds 800; each has at most
   3 H2 sections besides a closing section; the opening states what the article covers; the key
   message is conveyed in the opening; no code block and no 確認方法 notice in these conceptual
   articles; no fabricated results or first-person verification claims.
6. Live: a procedural brief (code strategy 実行できるサンプル, verification method empty) still yields
   a 確認方法 section with the unverified notice (spec 044 regression).
7. The 一番伝えたいこと field shows suggestion chips, user input wins over suggestions, and the value
   reaches the outline request and the confirmation card.
8. Existing backend tests and frontend lint/build pass.

## Delegated decisions
- User participation: a new 一番伝えたいこと field with AI candidates (user answer 1a, 2026-10-20).
- Length: about 700 characters, planned upstream, not compressed afterwards (user, 2026-10-20).
- Opening states the article's subject; sections lead with conclusions; no code blocks for conceptual
  topics; 確認方法 forced only for procedural articles (user answer 3「同意」, 2026-10-20).
- Scope `generate_new` only (recommendation, accepted implicitly with 1a; improve flow would lose
  author content).
- Plain-GPT study prompt gains 「700字以内の」 (user answer 2a) — experiment protocol, outside this
  repo's code.
- Procedure detection for the notice = presence of a fenced code block (recommendation; deterministic
  per L-039).

## Open questions
(none)
