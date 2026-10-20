# Design — Concise, key-message-first articles in the new-article flow

User-facing copy stays Japanese; no emoji. No new icons.

## Flows
新しく記事を作る (unchanged entry):
1. The user types an idea and clicks ブリーフ候補を作る.
2. Suggestion chips now also appear under 一番伝えたいこと (up to 3). The user clicks one, edits it,
   or types their own. If they leave it empty, the AI's most natural candidate is used as the default,
   like every other suggested field.
3. 構成案を作る (the spec 044 practice-info follow-up still runs first when its fields are empty).
4. The outline message lists: the key message, at most 3 points each with a one-line takeaway, and
   今回は扱わないこと. The confirmation card shows a 伝えたいこと row above 構成案.
5. はい generates the article (about 700 characters). いいえ returns to the form, where the user can
   change 一番伝えたいこと and request a new outline.

## Layout & states
- `BriefFields` (non-compact): order becomes トピック → **一番伝えたいこと** → 記事タイプ → 想定読者 →
  目的 → … (rest unchanged). It uses the existing `CandidateField` component (chips + textarea,
  `multiline`), so spacing, disabled state while streaming, and chip styling match the other fields.
- Empty state: no chips until suggestions exist; only the input with its placeholder.
- Compact mode (improve flow): the field is not rendered.
- `PromptProposalCard`: new `Row label="伝えたいこと"` shown only when the brief has a key message,
  placed after トピック.
- The generated article itself: H1 title, 1-2 sentence opening, at most 3 H2 points, a short close.
  No new UI for it.

## Copy
- Field label: 一番伝えたいこと
- Placeholder: 例: AI に頼む前に、誰のどんな困りごとを解決するかを一文で決める
- Card row label: 伝えたいこと
- No helper text under the field (subtractive UI rule).

## Decided by user
- Add the 一番伝えたいこと field with AI candidates (1a, 2026-10-20).
- Article target about 700 characters, quality through upfront selection (2026-10-20).
- Field placement under トピック and the copy above: recommendation, open to change at the spec gate.
