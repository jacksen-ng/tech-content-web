# Design — Practice-information elicitation and no-fabrication guard

- **Status:** implemented (2026-10-02; browser checks T8-T9 waived)
- **Spec:** 044-practice-info-no-fabrication

## Placement
The new group sits inside the existing `generate_new` brief form in the left column of
`/workspace`, after 解決 and before コード方針, in the non-compact form only. It reuses the existing
`Field` / `CandidateField` styling and the `field-input` class, so it adds no new outer surface
(CLAUDE.md §4 subtractive polish). The group has one heading, 実践情報, styled like the existing
field labels; no explanatory microcopy.

## Fields
| Key | Label | Input | Placeholder |
|---|---|---|---|
| `prerequisites` | 前提知識 | multiline | 例: Git と npm の基本操作ができる |
| `environment` | 実行環境・バージョン | multiline | 例: macOS 15 / Node.js 24 / Claude Code 2.1 |
| `verification_method` | 確認方法 | multiline | 例: npm test を実行し、すべてのテストが通ることを確認する |
| `actual_result` | 実際の結果 | multiline | 例: 12 件のテストがすべて成功した |
| `limitations` | 適用できない条件 | multiline | 例: Windows では未検証 |

None of the five fields shows AI suggestion chips. They are plain author inputs.

## Follow-up flow
Trigger: the author clicks 構成案を作成 while 実行環境・バージョン or 確認方法 is empty and the
follow-up has not been acknowledged for the current article.

Instead of sending the request, an inline block appears directly above the 構成案を作成 button, inside
the same panel:

- Text: 実行環境と確認方法が未入力です。読者が同じ結果を再現できるよう、分かる範囲で入力してください。
- Primary button: 入力する. Closes the block, sends nothing, and moves focus to the first empty field
  of the two.
- Secondary button: 未確認のまま進む. Records the acknowledgment and sends the outline request as
  today.

States:
- Default: block hidden.
- Shown: 構成案を作成 is disabled while the block is visible, so the only ways forward are the two
  buttons (lesson L-012).
- Streaming: both buttons are disabled together with the rest of the form.
- After acknowledgment: later clicks of 構成案を作成 send directly. The acknowledgment resets when the
  author switches workflow or starts a new article.
- Both fields filled: the block never appears.

Only the text above is new user-facing copy. No emoji; no new icons.

## Article output (what the reader sees)
- The article always contains a 確認方法 section.
- With a verification method in the brief, the section explains it in the author's terms, and the
  actual result appears only as the author stated it.
- Without one, the section contains the sentence この手順の確認方法は著者が未確認です。 and no
  invented commands or results.
- Environment and version details appear only when the brief or grounded evidence supplies them.
