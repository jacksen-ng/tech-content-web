# Implementation — Concise, key-message-first articles in the new-article flow

- **Status:** implemented (2026-10-20, b60b63a)
- **Spec:** 048-concise-key-message-articles
- **Branch:** none proposed; recent specs landed on `main`. Every Git action waits for the user's
  explicit approval.
- **Domain skills:** tcw-backend (slices 1-3), tcw-frontend (slice 4).

## Slice 1 — `key_message` brief field and suggestions (backend)
- `backend/api/schemas/chat.py` `ArticleBrief`: `key_message: str | None = Field(default=None, max_length=300)`.
- `backend/agents/workflow.py`:
  - `_FIELD_LABELS["key_message"] = "一番伝えたいこと"`; add to the `brief_context` key list after
    `topic`.
  - `BRIEF_SUGGESTION_SCHEMA`: add `key_messages` (array) to properties and required; add
    `key_message` to `article_brief` properties and required; remove `outline` from `article_brief`
    properties and required.
  - `brief_suggestion_prompt`: add 「- key_messages: 読者に一番伝えたいことを一文で表した候補を最大3件
    （記事全体がこの一文を支える形になるもの）」.
  - `parse_brief_suggestions`: return `key_messages`; merge `key_message`; drop `outline` from the
    merge key list.
  - `fallback_brief_suggestions`: `key_messages: []`, no outline.
- `backend/agents/content_agent.py` `_brief_block`: render `key_message` with its label.

## Slice 2 — Outline built around the key message
- `outline_support_prompt(brief)`: rewrite the outline requirements for `generate_new`:
  - start with 「伝えたいこと: …」 (the brief's key message, or one sentence the model chooses when empty);
  - at most 3 `##` points, each followed by a one-sentence takeaway;
  - a final line 「今回は扱わないこと: …」;
  - 確認方法 heading only when the brief has a verification method or the topic needs commands/code;
  - keep the no-invention line from spec 044; drop the tutorial/troubleshooting section templates.
  The suggestions part asks for at most 3 short lines about keeping the article focused.
- `outline_from_brief`: new keyword `concise: bool = False`. When true: `# topic`, the key message
  line, three `##` headings derived from problem / solution / reader outcome, no 確認方法 unless the
  brief has a verification method. `_generate_workflow_article` and the static fallback pass
  `concise=workflow == "generate_new"`; the improve path keeps the current output.
- `proposal_payload`: keep `key_message` in `article_brief` (already copied); no new top-level key.

## Slice 3 — Concise generation mode
- `backend/agents/prompts.py`:
  - `CONCISE_ARTICLE_RULES` (Japanese), stating it overrides the analysis data, publisher, playbook,
    style and engagement guidance:
    - 本文は 600 字前後、700 字を超えない。短くするために内容を削るのではなく、伝えたいことを支える要点だけを選んで書く。
    - 冒頭 1〜2 文で、この記事が何について書いていて、読後に何ができるかを示す。伝えたいことを冒頭で伝える。
    - 見出し（##）は要点 3 つまで＋短い結び。### は使わない。
    - 各節の最初の 1 文で結論を述べ、具体例を 1 つ添える。同じ内容を繰り返さない。
    - コマンドやコードが必要なテーマの場合だけコードブロックを使う。考え方や進め方のテーマでは使わない。
  - `ENGAGEMENT_LEVERS_BLOCK_CONCISE`: the current block minus the 「記事が長いほど…」 clause and the
    「十分な深さ」 bullet.
  - `CONTENT_GENERATION_USER_TEMPLATE_CONCISE`: requirement 4 becomes 「コードはテーマに必要な場合のみ」,
    and the article asks for the concise shape.
  - `PRACTICE_INFO_RULES`: 「必ず「確認方法」の節を設けてください」 becomes 「手順やコマンドを含む記事では必ず
    「確認方法」の節を設けてください」; the remaining no-fabrication rules are unchanged.
- `backend/agents/content_agent.py` `generate_article`: keyword `concise: bool = False`; when true use
  the concise engagement block and user template and append `CONCISE_ARTICLE_RULES` to the system and
  user prompts. `ensure_unverified_notice` is applied only when `"```" in text`.
- `backend/agents/main_agent.py` `_generate_workflow_article`: pass `concise=workflow == "generate_new"`.
- Grep (L-040) every block composing the final prompts for length, depth, H2-count and code rules
  before writing; record any extra conflict found in the deviation log.

## Slice 4 — Frontend field and card row
- `frontend/lib/types.ts`: `ArticleBrief.key_message?: string | null`;
  `BriefSuggestions.key_messages?: string[]`.
- `frontend/components/workflow/WorkflowPanel.tsx` `BriefFields`: `CandidateField` 一番伝えたいこと after
  トピック inside the `!compact` branch, `suggestions={briefSuggestions?.key_messages}`, `multiline`,
  placeholder per design.md.
- `frontend/components/intent/PromptProposalCard.tsx`: 伝えたいこと row when
  `payload.article_brief?.key_message` is set.
- `withSuggestedDefaults` stays as is (user input wins); verify no other path copies or resets the
  brief without the new field (L-041 grep).

## Tier-2 actions this spec authorizes
Edits to the files above, new or updated unit tests under `backend/tests/`, container-based test,
lint and build runs, local `docker compose` runs (starting Docker Desktop if needed), and live LLM
generations through the backend code in a container for verification (about 10-15 calls).

## Tier-1 pauses
- Commit and push wait for explicit approval. The browser checks (testing.md T9) need the deployed
  build, so they run after the user approves the push.
- Any delete waits for per-action approval.
- Copy or layout changes beyond design.md return to the user.

## Deviation log
- **2026-10-20, slice 4 — stale outline cleared (L-041).** `runPropose` stores the outline-time brief,
  including its `outline`, in page state. A later 構成案を作る after editing 一番伝えたいこと would send
  that stale outline, and the backend reuses any brief outline instead of generating one.
  `handleGenerateOutline` now sends `outline: null`, so every outline request regenerates around the
  current key message. Intent unchanged.
- **2026-10-20, slice 1 — `BriefSuggestions` API schema.** Added `key_messages` to the documentary
  `BriefSuggestions` model in `backend/api/schemas/chat.py` (the SSE route forwards the raw dict, so
  this is for schema accuracy only).
