# Design — Unexplained-variance hypothesis figure + /slide page

## Flows

Deck flow: … → 06 分析結果①(分散分解) → 07 分析結果②(内訳) → **08 分析結果③(未説明部分)** →
知見の活用 → … Slide count 11 → 12; navigation unchanged.

## Layout & states

**Figure `fig_unexplained_map.png` (+ `_slide` variant)**
- Top: the familiar 100% stacked bar (same geometry/colors as `fig_variance_decomposition`),
  but 外的要因 and 内容構造 segments rendered at reduced opacity so the gray 72.2% segment
  is the visual subject; the narrow 7.1% keeps its above-bar callout omitted (labels 20.7% /
  7.1% / 72.2% only, small, since the bar is context here).
- Below: four equal-width boxes with dashed gray borders, connected to the gray segment by
  two short leader lines. Boxes contain label + one supporting line, **no digits anywhere**:
  1. 未測定の内容品質 — 構造では捉えられない記事の質・著者の執筆スキル
  2. 拡散のダイナミクス — 初期拡散・共有は媒介変数問題を避けるため設計上除外
  3. モデル外の関係 — 線形モデルで捉えられない非線形・交互作用
  4. ランダムな変動 — 偶然によるばらつき
- Section label above the boxes: 「仮説・未測定(数値での分解は不可能)」.
- Report variant: white bg + suptitle 「未説明部分 72.2% の性質」+ method sub-line;
  slide variant: transparent, no suptitle.
- Footnote: 「注:枠内は候補要因の仮説であり、大きさや順序は寄与の大きさを意味しない。」

**Slide 08 — 分析結果③ (`kind: 'unexplained'`)**
- Same content natively: compact stacked bar (h-14, muted blue/teal, prominent gray) on
  top; below, a 4-column grid of dashed-border cards (`border-dashed`), each label +
  one-line detail in muted text; section label and footnote as in the figure.
- Static content, no states.

## Copy

- Slide 08 — eyebrow 分析結果, title 「残りの72.2%は、未測定の要因と偶然が占める」,
  subtitle 「未説明部分は数値で分解できないため、候補となる要因を仮説として示す。」
- Box copy as listed above (identical between figure and slide; full-width punctuation).
- All copy Japanese; no emoji; icon for the slide: `CircleHelp` (lucide-react).

## Decided by user

- AI-coding study data only — no professor/python comparison anywhere on this surface.
- Hypothesis boxes carry no numbers and equal visual weight (red-line consequence).
