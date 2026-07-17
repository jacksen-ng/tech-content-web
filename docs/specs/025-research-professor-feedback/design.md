# Design — Research page: professor feedback round

## Layout & states

- Hero: h1 two lines — 「AIコーディング分野における」/「階層的重回帰を用いた要因分析と執筆支援システム」.
- 04 comparison table (`research-compare-table`): 3-column grid
  (観点 160px | 既存研究 1fr | 本研究 1fr), header row + 5 body rows, hairline
  separators matching `research-data-rows`; body text inherits the bold/enlarged
  typography; 本研究 column slightly emphasized (darker ink).
- 05: `research-data-rows` with labels 対象データ / 標本 / 目的変数 / 分析方法 / 頑健性確認.
- 06: highlight block gains the R² progression sentence; the four finding cards
  gain coefficient values in their descriptions.

## Copy (Japanese, numbers from reports/results.md)

Table rows (観点 | 既存研究 | 本研究):
1. 対象プラットフォーム | Stack Overflow などの Q&A・議論型が中心 | 記事型の Qiita を対象とし、完結した記事への反応を扱う
2. 言語圏 | 英語圏コミュニティが中心 | 日本語のエンジニアコミュニティ
3. 対象分野 | プログラミング全般 | AI コーディング／Vibe Coding に限定
4. 著者要因の扱い | 評判と人気の関連の報告にとどまる | 統制変数として先に投入し、内容特徴の追加的説明力を検討
5. 執筆支援への接続 | 文書の自動生成・自動評価が中心 | 知見を人が判断できる執筆支援の設計原則へ接続

05 rows:
- 対象データ: Qiita の AI コーディング／Vibe Coding 関連 9 タグ、2025 年以降の記事
- 標本: 重複除去後の母集団 8,242 記事から、固定シードの単純無作為抽出で 1,000 記事
- 目的変数: log(1 + いいね数)。記事品質ではなく、コミュニティ反応の一指標として扱う
- 分析方法: 階層的重回帰。第 1 ブロックで外的要因（フォロワー数、投稿時間帯、曜日、経過日数）を投入し、第 2 ブロックで内容特徴（本文長、コードブロック数、見出し数、外部リンク数、画像数、タグ数）を追加
- 頑健性確認: 上位 1% 除外、分位点回帰、ロジスティック回帰、多重共線性の確認（VIF < 5）

06 highlight p: 外的要因のみのモデルは R² = 0.207、内容特徴を加えると R² = 0.278。この差 ΔR² = 0.071 が、統制後にも残る内容特徴の説明力です（因果効果や予測精度ではありません）。
06 findings:
1. 内容特徴には追加的な説明力が残った — description unchanged (ΔR² in highlight)
2. フォロワー数は最も強い関連（β = +0.38）— 到達度＝既存オーディエンス規模として解釈
3. 見出し数は正（高反応帯では 0.11 → 0.49 に増幅）、コードブロック数は負（β = −0.21）
4. 外部リンク数は有意な関連なし（β ≈ 0）
