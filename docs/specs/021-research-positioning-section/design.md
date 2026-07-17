# Design — 021-research-positioning-section

- **Status:** implemented
- **Spec:** 021-research-positioning-section

## Placement (Tier-1 decision — options)

**Option A (recommended): new section 03, between 研究目的と問い and 研究設計.**
Academic ordering: background → questions → positioning (where the study stands in the
literature) → method. The reader meets the gap argument before the method that fills it.
Subsequent sections renumber 04–09.

Option B: new section 08, immediately before 関連研究・参考文献. Keeps the method/results flow
untouched and reads as an introduction to the reference list; but the positioning argument then
arrives after the reader has already seen results, weakening the defense narrative.

Option C: fold into the existing 研究の意義 section. No renumbering, most subtractive; but mixes
two different lenses (contribution vs literature-relative position) in one section and makes both
harder to scan.

## Overlap note
研究の意義 keeps its three cards (contribution lens). The new section takes the
literature-relative lens. The first 意義 card (領域を限定する) thematically touches the vertical
condition but argues *why narrowing is a contribution*, not *where the study sits among prior
work* — accepted overlap, no edits to 意義.

## Layout & states (Option A)
Reuses existing patterns only — one section, no cards, no new CSS:
1. `research-section-lead` paragraph — one-sentence positioning statement.
2. `research-contribution-grid` — three articles for the three-condition intersection
   (same pattern as 研究の意義, h3 + p).
3. `research-data-rows` — four label/value rows contrasting the four adjacent literature
   clusters (same pattern as 研究設計's study rows).
4. `research-source-note` — honest scope caveat line.
Section participates in the page's existing `ScrollReveal` wrapper like every other section.
No interactive states; static content.

## Copy (Japanese, final)

Section title: `研究の位置付け` (number per placement option).

Lead:
`隣接する研究は Q&A や議論型プラットフォームを中心に蓄積されてきました。本研究は、対象・言語・領域の三つの条件が交差する、これまで検討されてこなかった位置に立ちます。`

Three-condition grid:
1. h3 `記事型コミュニティ` / p `Stack Overflow の Q&A や GitHub Discussions の議論ではなく、まとまった実務経験を共有する記事型プラットフォームを対象とします。`
2. h3 `日本語の知識共有基盤` / p `英語圏中心の既存研究に対し、日本語のエンジニアコミュニティである Qiita を対象とします。`
3. h3 `変化の速い垂直領域` / p `一般的なプログラミング記事ではなく、AI コーディング／Vibe Coding という変化の速い領域に限定します。`

Cluster-contrast rows (label / value):
- `知識共有研究` / `Q&A や議論を扱う既存研究に対し、記事という完結した知識単位へのコミュニティ反応を扱います。`
- `反応要因研究` / `著者の評判が人気と関連するという知見を、本研究では統制すべき外的要因として研究設計に組み込みます。`
- `記事特徴研究` / `英語圏 Q&A の個別特徴の分析に対し、外的要因を統制した後の内容特徴の追加的な説明力を検討します。`
- `文書生成研究` / `文書の自動生成と評価に対し、コミュニティ反応の実証知見を人が確認できる執筆支援の設計原則へ接続します。`

Source note:
`この位置付けは検索範囲内で確認された研究上の空白に基づくものであり、網羅的な不存在の証明ではありません。個別の文献は「関連研究・参考文献」を参照してください。`

## Accessibility / conventions
Japanese copy, no emoji, no icons needed, heading hierarchy follows existing sections
(h2 in section header, h3 inside grid articles).
