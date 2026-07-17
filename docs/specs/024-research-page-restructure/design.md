# Design — Research page restructure

## Flows

No interaction changes; reading order changes to: hero → 背景・研究目的 → 関連研究 →
位置付け → 設計 → 結果 → システム → 予定 → closing.

## Layout & states

- Hero: h1 only. Existing hero spacing kept; no replacement element for the eyebrow.
- 02 背景・研究目的: emphasized prose block (`research-prose is-strong`: 15px→18px,
  font-weight 650, darker ink) followed by the RQ ordered list (unchanged styling).
- 03 関連研究: section lead (one sentence, reworded from the current positioning lead
  to introduce adjacent research streams) + the four `research-data-rows` contrast
  rows + the full reference link list (existing `research-reference-list` styling).
- 04 研究の位置付け: three condition cards → gap/source note → the three 意義 cards
  appended as a second `research-contribution-grid`.
- 05/06/07: content unchanged, numbers shift; 06 主な結果 keeps `tone="dark"`.
- 08 今後の予定: `research-limit-list` styling kept; items rewritten in plan tone.

## Copy (Japanese)

- Section titles: 背景・研究目的 / 関連研究 / 研究の位置付け / 研究設計 / 主な結果 /
  執筆支援システムへの接続 / 今後の予定.
- 今後の予定 items (facts preserved from 限界と今後の課題):
  1. コード周辺の説明量、再現手順、バージョン表記など、完成済み分析に含まれない構造特徴を次の特徴設計として追加する。
  2. Qiita・9 タグ・2025 年以降という対象範囲を広げ、他の媒体・領域・期間への一般化を追加検証する。
  3. フォロワー数に代わる、著者の到達度を捉えるより適切な指標を検討する。
  4. 執筆支援システムの有用性、制御感、負担、記事品質を対象とした評価設計を行い、検証を実施する。
  5. 観察データに基づく関連分析であるという前提を維持し、因果的な「いいね最適化」に踏み込まない方針を今後の評価にも引き継ぐ。

## Decided by user

- Small hero captions deleted; 卒業研究 eyebrow deleted; 背景 prose bold + larger;
  8-page order as specified; 意義 → 04; 予定 = plan-tone rewrite (2026-07-17).
