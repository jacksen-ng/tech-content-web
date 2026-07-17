# Design — Positioning: why Qiita + concrete gap examples

## Layout (section 04, top to bottom)

lead → existing 既存研究/本研究 table → sub-lead 「具体例では、次のような研究蓄積と
空白があります。」 → gap-examples table (`research-compare-table`, header
観点 | 既存研究の例 | 日本語圏の空白) → sub-lead 「その空白の中で Qiita を対象と
する理由は次の三点です。」 → 3-card grid (`research-contribution-grid`) → existing
source note → existing 意義 cards.

## Copy (Japanese)

Gap-examples rows:
1. 著者の評判 | Stack Overflow では、回答者の評判やシグナルが人気・影響力に与える効果が分析されている（Merchant et al.） | 日本語の記事型プラットフォームでは、著者要因を統制した定量分析が見当たらない
2. 投稿の内容特徴 | コードコメントと有用性（Figl et al.）、再現可能性（Mondal et al.）、技術的文脈（Galappaththi et al.）など、投稿の内容特徴の研究が蓄積している | Qiita の記事を対象に、内容特徴とコミュニティ反応の関連を統制付きで検討した研究は確認できていない
3. 執筆支援への接続 | 生成 AI による技術文書の生成・文書化の研究が進んでいる（de Souza et al.、Sarker & Ifty） | コミュニティ反応の実証知見を、書き手が判断できる執筆支援の設計へ接続する研究は見当たらない

Why-Qiita cards:
1. 記事型の経験共有 — Q&A の断片的な回答ではなく、実務経験をまとまった記事として共有する文化が中心であり、執筆支援の対象と直接対応する。
2. 国内最大級の日本語コミュニティ — 会員数 150 万人を超える日本語エンジニアコミュニティであり、日本語圏の知識共有を代表する基盤である。
3. AI コーディング記事の増加 — 個人開発 × AI の記事トレンドが公式に報告されており、変化の速い本分野への反応を観察できる。
