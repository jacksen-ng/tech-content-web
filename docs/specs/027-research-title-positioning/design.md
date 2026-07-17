# Design — Shorten research title and consolidate positioning

## Flows

The visitor opens `/research`, reads the shorter research title, then reaches section 04 and reads:
bounded positioning lead → one comparison table → one why-Qiita sentence → search-scope disclaimer.

## Layout & states

- Hero: preserve the current full-viewport surface and encode a phrase-level line break after
  `AIコーディング記事の`.
- Section 04: reuse `research-compare-table` with five rows. Remove the second comparison table and
  both three-card grids. Reuse `research-section-lead` for the why-Qiita sentence and
  `research-source-note` for the disclaimer.
- Static content only; no loading, empty, or error states.

## Copy

### Hero

`AIコーディング記事の`  
`コミュニティ反応分析と執筆支援`

### Positioning lead

`既存研究は英語圏の Q&A 型プラットフォームを中心に蓄積されています。一方、日本語の記事型コミュニティを対象とした研究は、検索範囲内では限定的です。`

### Comparison table

| 観点 | 既存研究 | 本研究 |
| --- | --- | --- |
| 対象分野 | プログラミング一般、開発者の知識共有、技術文書生成を広く対象 | AI コーディング／Vibe Coding に限定 |
| 言語圏 | 英語圏の開発者コミュニティを中心に研究が蓄積 | 日本語のエンジニアコミュニティを対象 |
| 対象プラットフォーム | Stack Overflow などの Q&A 型、GitHub Discussions などの議論型が中心 | 完結した実務記事を共有する記事型プラットフォーム Qiita を対象 |
| 著者要因の扱い | 著者の評判・影響力と投稿の人気との関連を検討 | フォロワー数や公開条件を先に統制し、内容特徴の追加的な説明力を検討 |
| 執筆支援への接続 | 技術文書の生成・文書化・自動評価を扱う研究はあるが、コミュニティ反応の実証知見との接続は限定的 | 分析知見を、日本語で執筆する書き手が構成・根拠・適用条件を判断し、編集できる支援へ接続 |

### Why Qiita

`Qiita は、実務経験を完結した記事として共有する日本語コミュニティであり、AI コーディング記事の増加を観察できるため対象としました。`

### Disclaimer

`この位置付けは検索範囲内で確認された研究上の空白に基づくものであり、日本語圏に関連研究が存在しないことを意味しません。個別の文献は「関連研究」を参照してください。`

## Decided by user

- Use `AIコーディング記事のコミュニティ反応分析と執筆支援` as the title.
- Position the contribution as support for Japanese-language writing against an English-centred
  prior-work landscape, without making an absolute nonexistence claim.
