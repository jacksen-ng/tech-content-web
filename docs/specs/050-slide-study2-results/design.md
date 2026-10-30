# Design — Add study 2 results to the /slide deck

User-facing copy is Japanese; no emoji; icons from lucide-react. Layout follows the existing slide
card (eyebrow pill, h2 title, optional subtitle, content area, icon tile on the right).

## Flows
Unchanged: arrow keys / 戻る / 次へ / 最初へ; page label becomes `NN / 15`.

## Slide order (15)
1 研究テーマ (updated) · 2 背景 · 3 問題意識 · 4 研究目的 (one bullet added) · 5 分析設計 ·
6-8 分析結果 · 9 知見の活用 · 10 提案 · 11 システム概要 · **12 評価実験** · **13 評価実験の結果** ·
**14 読者の声** · 15 研究の意義.

## Copy and layout

### Slide 1 — 研究テーマ (updated)
- title: `AIコーディング記事のコミュニティ反応分析と執筆支援`
- subtitle: `Qiita記事の分析から、生成AIによる執筆支援と読者評価へ`
- body: `AIコーディング・Vibe Codingに関する技術記事を対象に、コミュニティ反応に影響する要因を分析し、その知見を執筆支援システムへ接続する。さらに、システムで書いた記事を読者に評価してもらい、効果を確かめる。`

### Slide 4 — 研究目的 (one bullet appended)
- `執筆支援システムで書いた記事と、一般的な生成AIで書いた記事を、読者による評価で比較する。`

### Slide 12 — 評価実験 (kind `experiment`, icon `Users`)
- eyebrow `評価実験`
- title `支援システムの記事と、生成AIに一文で依頼した記事を読み比べる`
- subtitle `読者30人が、3つのテーマについて1本ずつ読み、両方の書き方の記事を必ず読む。`
- Content: two side-by-side cards
  - 本システム (blue rule): `タイトルを入力し、構成案と見出しを含む約600字の記事を生成` /
    `モデル: GPT-6 Luna`
  - 一般的な生成AI (teal rule): `「〜というテーマで、700字以内の記事を書いてください」と一文で依頼` /
    `モデル: GPT-6 Luna（同じモデル）`
- Below: a row of three plain facts
  - `テーマ` → `考え方を扱う3テーマ（コードなし）`
  - `読者` → `30人（2つのフォームに15人ずつ）`
  - `評価` → `分かりやすさ・自分でも試せるか・良い記事か（5段階）、理解度テスト、一番良かった記事`

### Slide 13 — 評価実験の結果 (kind `evaluation`, icon `BarChart3`)
- eyebrow `評価実験の結果`
- title `読者の評価に、はっきりした差は見られなかった`
- subtitle `30人の平均。どの指標も差は小さく、統計的に意味のある差はない。`
- Content: one row per metric, label on the left, two thin horizontal bars (本システム / 一般的な生成AI)
  scaled to the metric maximum, value at the bar end, one decimal.
  - 分かりやすさ（5段階） 3.4 / 3.4
  - 自分でも試せる（5段階） 3.3 / 3.2
  - 良い記事（5段階） 3.5 / 3.4
  - 理解度テスト（2問中の正答数） 1.5 / 1.6
- Legend: blue square 本システム, teal square 一般的な生成AI.
- Callout box: `一番良かった記事に本システムを選んだ人: 13人 / 30人（ランダムに選んだ場合の期待値は15人）`

### Slide 14 — 読者の声 (kind `voices`, icon `MessageSquareText`)
- eyebrow `読者の声`
- title `本システムは「見やすさ」、生成AIは「短さ」が評価された`
- subtitle `自由記述の主な感想（要約）`
- Content: two cards (one per method), each with 良かった点 and 気になった点 side by side
  - 本システム: 良 `見出しや箇条書きで見やすい`, `要点ごとに分かれている`; 気 `少し長い`,
    `具体例が少ない`
  - 一般的な生成AI: 良 `短くて端的`, `最後まで読みやすい`; 気 `見出しがなく、文字が続いて読みにくい`
- Bottom box 考察: `同じモデルにタイトル以外の情報を与えずに書いたため、内容はほぼ同じになった。見出しによる読みやすさと、長さの負担が打ち消し合ったと考えられる。`

## Layout & states
Static content; no loading/empty/error states. Bars are plain divs (no chart library). At the
existing max-w-6xl card, all three new slides fit without vertical scroll at 1280 px.

## Decided by user
- 15 slides (exception to the 8-slide rule), short title, no 今後の計画, simple wording.
