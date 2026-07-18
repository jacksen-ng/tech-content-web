# Design — LMG within-block breakdown + result slides in /slide

## Flows

Deck flow: … → slide 05 分析設計 → **06 分析結果①(分散分解)** → **07 分析結果②(内訳)** →
期待される知見 → … Navigation (arrow keys / buttons) unchanged; slide count 9 → 11.

## Layout & states

**Slide 06 — 分析結果① (`kind: 'decomposition'`)**
- One full-width 100% stacked horizontal bar (CSS flex, rounded, three segments):
  外的要因 20.7% (accent blue tone) / 内容構造の追加寄与 7.1% (teal tone) / 未説明部分
  72.2% (muted gray). Percent labels inside segments; the 7.1% label sits above the bar with
  a connector since the segment is narrow.
- Legend under the bar, one line per segment listing its constituent variables (same wording
  as `fig_variance_decomposition.png`).
- Footnote row: non-causal note + one-line comparison 「既存研究(pythonタグ)では未説明部分は約89%」.

**Slide 07 — 分析結果② (`kind: 'breakdown'`)**
- Two stacked sections (外的要因 20.7% の内訳 / 内容構造 7.1% の内訳), each a list of rows:
  variable name — horizontal share bar scaled to % of block — share label.
- Rows for non-significant variables render muted (gray bar + 「有意でない」 tag);
  コードブロック数 carries a 「負の関連」 tag (accent-red text, no emoji).
- Footnote: LMG method line + shares-sum-to-100-per-block note.
- Static content; no loading/empty/error states (hardcoded constants like the rest of the deck).

Numbers (traced to `reports/results.md` LMG section; source of truth `lmg_results.json`;
one-decimal shares — integer rounding would total 101% in Block 2):
外的要因 — フォロワー数 66.9% / 記事経過日数 25.9% / 曜日 4.8% n.s. / 投稿時間帯 2.4% n.s.
内容構造 — 本文長 45.7% / 画像数 21.8% / 見出し数 17.2% / コードブロック数 8.6% 負 / タグ数 5.1% n.s. / 外部リンク数 1.6% n.s.

**Matplotlib figures (research artifacts, mirror the slide content)**
- `fig_variance_breakdown.png` (report: white bg, JP title) and `_slide.png` (transparent,
  no suptitle): two horizontal grouped panels matching slide 07's numbers and flags.
- `fig_variance_decomposition_slide.png`: spec-029 chart re-rendered transparent, suptitle
  dropped, method sub-line and legend kept.

## Copy

- Slide 06 — eyebrow 分析結果, title 「外的要因が20.7%、内容構造がさらに7.1%を説明する」,
  subtitle 「階層的重回帰(n = 1,000、目的変数 log(1 + いいね数))」, footnote
  「観察データに基づく関連の分解であり、因果効果を示すものではない。」
- Slide 07 — eyebrow 分析結果, title 「外的要因の中心はフォロワー数、内容構造の中心は本文長」,
  subtitle 「LMG法(投入順序に対して平均した増分R²)による相対重要度分解。割合は各ブロック内で合計100%。」
- Slide 05 subtitle replacement: 「分析結果は今後の検証対象であり、この発表では研究設計と提案システムを中心に示す。」
  → 「1,000件のQiita記事に対する分析結果を、次の2枚のスライドで示す。」
- All copy Japanese; icons lucide-react (`BarChart3` for 06, `ListTree` for 07); no emoji.

## Decided by user

- 方案 B: total bar + two-level within-block breakdown (this session).
- Native React rendering in `/slide`; PNGs serve the external PPT only (recommended here,
  approved with this doc set).
- Slide 05 subtitle update to stop claiming results are pending (approved with this set).
