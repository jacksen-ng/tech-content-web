# Variance Decomposition of Qiita "Likes" in the AI-Coding / Vibe-Coding Niche — Results Report
# AI コーディング／バイブコーディング領域における Qiita「いいね数」分散分解 — 結果レポート

This report has two self-contained language versions: **Part I (English)** and **Part II (日本語)**. They are parallel translations of the same analysis.
本レポートは独立した二言語版で構成される：**Part I（English）** と **Part II（日本語）**。両者は同一分析の対訳である。

---
---

# Part I — English

## 0. Executive Summary

We replicate a professor's hierarchical-regression decomposition of Qiita "likes" variance — originally run on 1,000 `python` articles (2025) — within the AI-coding / vibe-coding niche (9 tool tags, `created_at >= 2025-01-01`, n = 1,000 simple random sample, seed 20250101). The aim is variance decomposition, not prediction; the model is fixed to a statsmodels linear hierarchical regression.

**Headline.** The niche has a different variance structure, and we can characterize *how*.

1. **The core finding replicates.** After controlling for external factors, content features still add **ΔR² = 0.071** (professor: 0.081) — the marginal value of good content is essentially the same across both corpora, and highly significant (F(6, 982) = 16.1, p ≈ 1×10⁻¹⁷).
2. **Variance is far less chance-dominated here.** Unexplained variance is **72%** versus the professor's 89%, because author reach matters much more: **follower count is the single strongest predictor (β = +0.38)**. AI-coding is an author/audience-driven topic with a strong rich-get-richer dynamic.
3. **The content levers shift.** External links — a quality signal in the `python` corpus (quantile β rising 0.10 → 0.52 in the upper tail) — are **inert here** (≈ 0, not significant). The upper-tail amplification itself *does* replicate, but on different variables: **headings (0.11 → 0.49)** and **followers (0.29 → 0.71)**. High-engagement AI-coding posts are sensitive to structure and author influence, not outbound links. Code-block count is negatively associated with likes (β = −0.21), matching the professor's sign.

**Robustness.** All VIF < 5 (no multicollinearity; the 7-level weekday needs no downgrade). Dropping the top 1% of likes barely moves the decomposition (ΔR² 0.071 → 0.068). The logistic (0 vs. ≥ 1) model reproduces all four of the professor's coefficient signs (headings +, code blocks −, tags +, followers +).

**Key caveat.** Block-1's absolute R² is **not directly comparable**: part of the gap comes from including `article_age_days` (an exposure control the professor's model lacks) and from a different follower distribution. The defensible framing emphasizes the *structural contrasts* (ΔR² replication, lever shift), not "we explain more." Also, **follower count measures audience reach, not author skill** — see Limitations.

## 1. Study Design

- **Corpus.** 9 Tier-1 tool tags (`ClaudeCode, Cursor, GitHubCopilot, vibecoding, Cline, GeminiCLI, Devin, Windsurf, AIコーディング`), `created_at >= 2025-01-01`, deduplicated by item id.
- **Population & sampling.** Deduplicated population 8,242; fixed seed `20250101`, **full-window simple random sample of 1,000** (no selection on time, likes, or tag). The sampled id list is in `data/sample_frame.json`.
- **Quality filter** (fixed before analysis): drop articles with body < 100 characters; 0 dropped in this sample.
- **Dependent variable:** `log(1 + likes_count)`.
- **Block 1 (external factors):** `followers_log`, posting-hour band (morning / afternoon / evening / late-night, JST), weekday (7-level), `article_age_days`.
- **Block 2 (content features):** `log(body_length)`, code-block count, heading count, external-link count, image count, tag count.
- **Encoding.** Continuous predictors z-standardized; categorical predictors dummy-coded (references: hour = morning, weekday = Mon); `body_length` log-transformed because a single ~1.03 M-character outlier would otherwise dominate its standardization.
- **Reproducibility.** Seed fixed and logged; filter rules fixed before analysis; exact dependency versions in `requirements.txt`.

Sample profile: `likes_count` median 1, mean 8.55, max 816, **zero-likes ratio 37.7%** (logistic regression feasible); `article_age_days` ranges 0.7–516 days (full age span preserved).

## 2. Main Results — Hierarchical Regression

| Step | R² |
|---|---|
| Step 1 (Block 1, external factors only) | **0.207** |
| Step 2 (+ Block 2, content features) | **0.278** |
| ΔR² (added contribution of content) | **0.071** |
| Partial F test | **F(6, 982) = 16.10, p ≈ 9.85×10⁻¹⁸** |
| Unexplained | **≈ 72%** |

**Core conclusion.** Even after controlling for external factors, content features add **ΔR² = 0.071**, highly significant and **almost identical to the professor's baseline (0.081)**. This is the most directly comparable result (R² / ΔR² are scale-invariant).

### Full-model coefficients (semi-standardized, 95% CI)

| Variable | β | 95% CI | Significance |
|---|---|---|---|
| followers_log | **+0.378** | [0.317, 0.440] | p<.001 |
| article_age_days | **+0.268** | [0.203, 0.333] | p<.001 |
| log(body_length) | **+0.206** | [0.121, 0.290] | p<.001 |
| heading count | **+0.212** | [0.082, 0.341] | p=.001 |
| code-block count | **−0.208** | [−0.326, −0.089] | p<.001 |
| image count | **+0.123** | [0.057, 0.188] | p<.001 |
| external-link count | −0.058 | [−0.122, 0.006] | p=.077 (n.s.) |
| tag count | +0.040 | [−0.025, 0.105] | n.s. |
| posting hour / weekday (dummies) | — | — | mostly n.s. |

Takeaways: (1) **follower count is the strongest predictor** (β = +0.38); (2) **code-block count is negative** (same sign as the professor's logistic −0.29); (3) headings, images, and body length are positive; (4) external-link count is not significant.

Figure: `figures/fig_coefficients.png` (full-model standardized coefficients with 95% CI; Japanese axis labels).

### 2b. Within-block relative importance (LMG)

To describe what makes up each block's share, each block's R² is decomposed across its members with the LMG method (incremental R² averaged over all predictor orderings; Block 2 is computed with Block 1 always included, so its values sum to ΔR²). Computed by `scripts/lmg_decomposition.py`, which rebuilds the design matrix from `data/features.csv`, hard-verifies that it reproduces the Block 1 / Block 2 R² above (tolerance 1e-6), and writes `reports/lmg_results.json`. Shares sum to 100% within each block by construction; they measure explained variance only and carry **no direction**.

| Block 1 — external factors (R² = 0.207) | Share of block |
|---|---|
| follower count | 66.9% |
| article age (days) | 25.9% |
| weekday | 4.8% (dummies n.s.) |
| posting-hour band | 2.4% (dummies n.s.) |

| Block 2 — content features (ΔR² = 0.071, Block 1 always included) | Share of block |
|---|---|
| log(body_length) | 45.7% |
| image count | 21.8% |
| heading count | 17.2% |
| code-block count | 8.6% (negative association, β = −0.21) |
| tag count | 5.1% (n.s.) |
| external-link count | 1.6% (n.s.) |

External factors are essentially follower count plus exposure time (together 92.8% of the block); posting timing contributes almost nothing. Content's added contribution is led by body length, images, and headings; the code-block share reflects a **negative** association.

Figures: `figures/fig_variance_decomposition.png` (three-block 100% bar; `_slide` variant for presentations), `figures/fig_variance_breakdown.png` (within-block shares; `_slide` variant).

The unexplained 72.2% cannot be decomposed numerically. Candidate factors — unmeasured content quality (article quality and author skill that structural features cannot capture; Limitation 8), diffusion dynamics (deliberately excluded as mediators; Limitation 4), relations outside the linear model (nonlinearities and interactions), and random variation — are hypotheses, not measured contributions; the figure and the deck use these four labels verbatim (未測定の内容品質 / 拡散のダイナミクス / モデル外の関係 / ランダムな変動). Figure: `figures/fig_unexplained_map.png` (hypothesis map, deliberately number-free below the bar; `_slide` variant).

## 3. Multicollinearity (VIF)

**All VIF < 5** (highest: heading count 4.57, code-block count 3.81 — these co-vary with article size but stay below threshold). **The 7-level weekday shows no collinearity problem and needs no downgrade to a weekday/weekend binary.**

## 4. Robustness Checks

### 4a. Outlier exclusion (drop top 1% of likes)
Threshold likes = 178, 990 articles kept. Block1 R² 0.207 → **0.191**, Block2 R² 0.278 → **0.258**, ΔR² 0.071 → **0.068**. The decomposition is **robust** to outliers.

### 4b. Quantile regression (τ = 0.5 / τ = 0.9)
- **External-link count:** τ=0.5 **−0.01** / τ=0.9 **−0.08** (95% CI [−0.27, 0.12], includes 0; upper-tail effective n = 103). **The professor's upper-tail link amplification (0.10 → 0.52) is not replicated** — in AI-coding articles, outbound links are not the upper-tail quality signal they are in the `python` corpus.
- **The upper-tail amplification appears on other variables instead:** heading count +0.11 → **+0.49**, follower count +0.29 → **+0.71**, code-block count −0.13 → **−0.33** all strengthen at τ=0.9. That is, high-likes articles are more sensitive to structure and author influence — the phenomenon replicates structurally, but the lever differs.

Figure: `figures/fig_quantile_link.png` (external-link coefficient, τ=0.5 vs 0.9).

### 4c. Logistic regression (likes = 0 vs ≥ 1)
377 zero / 623 positive; events ≫ 10 × predictors, so this is a **full (not downgraded) result**. Standardized coefficients vs the professor's signs:

| Variable | This study β | Professor | Same sign? |
|---|---|---|---|
| heading count | +0.16 (n.s.) | +0.34 | ✓ |
| code-block count | −0.08 (n.s.) | −0.29 | ✓ |
| tag count | +0.09 (n.s.) | +0.25 | ✓ |
| follower count | **+0.39** (p<.001) | +0.18 | ✓ |

All four signs match; magnitudes are mostly weaker (headings / code / tags not significant), while followers are stronger. Also significant and positive: article_age_days +0.40, log(body_length) +0.32, image count +0.34.

## 5. Comparison Table (This Study vs Professor Baseline)

| Metric | Professor baseline | This study |
|---|---|---|
| Block 1 R² (external factors only) | 0.029 | 0.207 |
| Block 2 R² (+ content features) | 0.110 | 0.278 |
| ΔR² (added contribution of content) | 0.081 | 0.071 |
| Partial F test | F(8,987)=11.3, p≈2e-15 | F(6,982)=16.10, p=9.85e-18 |
| Unexplained | ≈ 89% | ≈ 72% |
| Quantile reg. external-link β (median / upper) | 0.10 / 0.52 | −0.01 / −0.08 |
| Logistic, heading-count β | +0.34 | +0.16 |
| Logistic, code-block-count β | −0.29 | −0.08 |
| Logistic, tag-count β | +0.25 | +0.09 |
| Logistic, follower-count β | +0.18 | +0.39 |

Figure: `figures/fig_likes_distribution.png` (distribution of likes: raw vs log).

## 6. Limitations

1. **Observational data — no causal claims.** All statements are associational ("is related to"), never "causes / drives."
2. **Limited corpus scope:** only Qiita, only these 9 tool tags, only `created_at >= 2025-01-01`.
3. **ΔR² is a conservative (lower-bound) estimate of content's contribution:** Block 1 enters first, so variance shared between external factors and content is attributed entirely to external factors.
4. **Early diffusion excluded:** initial likes / spread are a mid-process outcome ("途中経過"), not a cause; using them as predictors would introduce a mediator problem. `created_at` and `fetched_at` are retained as an interface for a future snapshot-based mediation analysis.
5. **Block 1 is not directly comparable to the professor:** our Block 1 R² (0.207) far exceeds the professor's (0.029), mainly because (a) follower count matters much more in this corpus (a genuine domain difference) and (b) we include `article_age_days` (β = +0.27, ≈ 7% of R²), which the professor's model lacks. **Inclusion of `article_age_days` still requires confirmation with the professor**; it is a mechanical control for exposure time, distinct in nature from the excluded "early diffusion."
6. **External-link heterogeneity not replicated:** a substantive domain difference, not estimation error.
7. **Coefficient scale:** linear/quantile β are semi-standardized (predictors z-standardized, outcome on the raw log(1+likes) scale); absolute-value comparison with the professor's link β should be read qualitatively (the professor's standardization is unknown). R² / ΔR² and logistic comparisons are unaffected.
8. **Follower count measures reach, not skill.** It is a stock of audience / reputation, not a measure of the author's coding skill or the quality of *this* article. The finding should be read as "author reach is the strongest associated factor," **not** "author skill matters more." (Followers may themselves be built on past good work, but that causal chain is untested here.)
9. **Corpus skew:** ClaudeCode is ≈ 68% of the sample (faithfully reflecting the population), so conclusions chiefly represent Claude-Code-related writing; `tag_count` is bounded by Qiita's 5-tag ceiling and has limited variance.

## 7. Design Advantage of This Corpus

All 9 tags name tools that emerged from mid-2024 onward, so article age is naturally compressed and **exposure-time confounding is more homogeneous than in the full `python` corpus** — making the separation of content features from external factors cleaner than in the professor's baseline corpus.

## 8. Reproducibility

- Seed `20250101`; population 8,242 → random sample 1,000.
- Data: `data/raw/articles.jsonl` (raw, gitignored), `data/features.csv` (feature table), `data/sample_frame.json` (sampling record).
- Analysis: `analysis/main.ipynb` (executed), `reports/main.html`, `reports/phase3_results.json`, `reports/figures/`.
- Environment: Docker `python:3.12-slim` + `.venv`; pinned versions in `requirements.txt` (numpy 2.4.6 / pandas 3.0.3 / scipy 1.17.1 / statsmodels 0.14.6 / matplotlib 3.10.9).
- Entirely local; statistical model fixed to statsmodels; no sample selection based on the dependent variable.

---
---

# Part II — 日本語

## 0. エグゼクティブ・サマリー

本研究は、教授が Qiita の `python` タグ 1,000 記事（2025年）に対して行った「いいね数」分散の階層的重回帰分解を、AI コーディング／バイブコーディング領域（ツール9タグ、`created_at >= 2025-01-01`、単純無作為抽出 n = 1,000、シード 20250101）で複製したものである。目的は分散分解であり予測ではない。モデルは statsmodels の線形階層回帰に固定する。

**主要な知見。** 本領域の分散構造は教授のコーパスと異なり、その違いを具体的に記述できる。

1. **中核的所見は複製された。** 外的要因を統制した後でも、内容特徴は **ΔR² = 0.071**（教授：0.081）の追加的説明力をもち、両コーパスで内容の限界的寄与はほぼ同等、かつ高度に有意である（F(6, 982) = 16.1, p ≈ 1×10⁻¹⁷）。
2. **分散が偶然に支配される度合いははるかに小さい。** 未説明部分は **72%**（教授は89%）であり、これは著者の到達度の寄与が大きいためである。**フォロワー数は単独で最強の説明変数であり（β = +0.38）**、AI コーディングは著者・読者主導で「強者がさらに強くなる」力学が働く話題である。
3. **内容のレバーが移動する。** `python` コーパスで品質シグナルであった外部リンク（分位点βが上位層で 0.10 → 0.52 に上昇）は、本領域では**不活性**（≈ 0、有意でない）。上位層での増幅現象そのものは複製されるが、対象変数が異なる：**見出し数（0.11 → 0.49）** と **フォロワー数（0.29 → 0.71）** である。高エンゲージメントの AI コーディング記事は、外部リンクではなく構成（見出し）と著者影響力に敏感である。コードブロック数はいいね数と負の関連をもち（β = −0.21）、教授の符号と一致する。

**頑健性。** 全変数の VIF < 5（多重共線性なし；7水準の曜日は降格不要）。いいね上位1%を除外しても分解はほとんど変化しない（ΔR² 0.071 → 0.068）。ロジスティック（0 vs. ≥ 1）モデルは教授の4係数の符号（見出し +、コードブロック −、タグ +、フォロワー +）をすべて再現する。

**重要な留保。** ブロック1の絶対 R² は**直接比較できない**：差の一部は、教授のモデルにない `article_age_days`（露出時間の統制）を含めたこと、およびフォロワー分布の違いに由来する。妥当な提示は「より多く説明できる」ではなく、構造的対照（ΔR² の複製、レバーの移動）を強調することにある。なお、**フォロワー数は到達度（オーディエンス規模）の指標であり、著者の実力ではない** — 「限界」を参照。

## 1. 研究設計

- **コーパス。** Tier-1 ツール9タグ（`ClaudeCode, Cursor, GitHubCopilot, vibecoding, Cline, GeminiCLI, Devin, Windsurf, AIコーディング`）、`created_at >= 2025-01-01`、item id で重複除去。
- **母集団と抽出。** 重複除去後の母集団 8,242 件；固定シード `20250101` による**全期間の単純無作為抽出 1,000 件**（時間・いいね・タグによる選択なし）。抽出 id の一覧は `data/sample_frame.json`。
- **品質フィルタ**（分析前に確定）：本文 100 文字未満の記事を除外；本標本では除外 0 件。
- **目的変数：** `log(1 + likes_count)`。
- **ブロック1（外的要因）：** `followers_log`、投稿時間帯（午前／午後／夜／深夜、JST）、曜日（7水準）、`article_age_days`。
- **ブロック2（内容特徴）：** `log(body_length)`、コードブロック数、見出し数、外部リンク数、画像数、タグ数。
- **符号化。** 連続変数は z 標準化；カテゴリ変数はダミー化（参照水準：時間帯=午前、曜日=月）；`body_length` は約103万文字の外れ値が標準化を支配するため log 変換。
- **再現性。** シードを固定・記録；フィルタ規則を分析前に確定；依存関係の厳密なバージョンは `requirements.txt`。

標本の概要：`likes_count` 中央値 1、平均 8.55、最大 816、**ゼロいいね比率 37.7%**（ロジスティック回帰が可能）；`article_age_days` は 0.7–516 日（全年齢区間を保持）。

## 2. 主要な結果 — 階層的重回帰

| ステップ | R² |
|---|---|
| Step 1（ブロック1 外的要因のみ） | **0.207** |
| Step 2（ブロック2 内容特徴を追加） | **0.278** |
| ΔR²（内容の追加寄与） | **0.071** |
| 偏 F 検定 | **F(6, 982) = 16.10, p ≈ 9.85×10⁻¹⁸** |
| 未説明部分 | **約 72%** |

**中核的結論。** 外的要因を統制した後でも、内容特徴は **ΔR² = 0.071** の追加的説明力をもち、高度に有意で、**教授の基準値（0.081）とほぼ一致する**。これは最も直接比較可能な結果である（R² / ΔR² は尺度不変量）。

### フルモデルの係数（半標準化、95% 信頼区間）

| 変数 | β | 95% CI | 有意性 |
|---|---|---|---|
| followers_log | **+0.378** | [0.317, 0.440] | p<.001 |
| article_age_days | **+0.268** | [0.203, 0.333] | p<.001 |
| log(body_length) | **+0.206** | [0.121, 0.290] | p<.001 |
| 見出し数 | **+0.212** | [0.082, 0.341] | p=.001 |
| コードブロック数 | **−0.208** | [−0.326, −0.089] | p<.001 |
| 画像数 | **+0.123** | [0.057, 0.188] | p<.001 |
| 外部リンク数 | −0.058 | [−0.122, 0.006] | p=.077（n.s.） |
| タグ数 | +0.040 | [−0.025, 0.105] | n.s. |
| 投稿時間帯・曜日（ダミー） | — | — | 多くが n.s. |

要点：(1) **フォロワー数が最強の説明変数**（β = +0.38）；(2) **コードブロック数は負**（教授のロジスティック −0.29 と同符号）；(3) 見出し・画像・本文長は正；(4) 外部リンク数は有意でない。

図：`figures/fig_coefficients.png`（フルモデルの標準化係数と 95% CI；日本語軸ラベル）。

### 2b. ブロック内相対重要度（LMG法）

各ブロックの寄与の内訳を記述するため、LMG法（増分決定係数をすべての投入順序に対して平均。ブロック2はブロック1を常に含めて計算するため合計は ΔR² に一致）で各ブロックの R² を構成要素に分解した。計算は `scripts/lmg_decomposition.py` が行い、`data/features.csv` から設計行列を再構築し、上記のブロック1/2 R² を許容誤差 1e-6 で再現することを検証したうえで `reports/lmg_results.json` に出力する。割合は構成上ブロック内で合計100%となり、説明分散の大きさのみを表し**関連の向きは含まない**。

| ブロック1 — 外的要因（R² = 0.207） | ブロック内割合 |
|---|---|
| フォロワー数 | 66.9% |
| 記事経過日数 | 25.9% |
| 曜日 | 4.8%（ダミーは有意でない） |
| 投稿時間帯 | 2.4%（ダミーは有意でない） |

| ブロック2 — 内容特徴（ΔR² = 0.071、ブロック1を常に含む） | ブロック内割合 |
|---|---|
| log(本文長) | 45.7% |
| 画像数 | 21.8% |
| 見出し数 | 17.2% |
| コードブロック数 | 8.6%（負の関連、β = −0.21） |
| タグ数 | 5.1%（有意でない） |
| 外部リンク数 | 1.6%（有意でない） |

外的要因は実質的にフォロワー数と露出時間であり（合わせてブロックの92.8%）、投稿タイミングの寄与はごく小さい。内容特徴の追加寄与は本文長・画像・見出しが中心で、コードブロック数の割合は**負の**関連に基づく。

図：`figures/fig_variance_decomposition.png`（3ブロックの100%バー、プレゼン用 `_slide` 版）、`figures/fig_variance_breakdown.png`（ブロック内割合、`_slide` 版）。

未説明の72.2%は数値では分解できない。候補要因 — 未測定の内容品質（構造では捉えられない記事の質・著者の執筆スキル、限界8）、拡散のダイナミクス（媒介変数問題を避けるため設計上除外、限界4）、モデル外の関係（線形モデルで捉えられない非線形・交互作用）、ランダムな変動（偶然によるばらつき） — はいずれも仮説であり、測定された寄与ではない。図と発表スライドはこの4ラベルをそのまま用いる。図：`figures/fig_unexplained_map.png`（仮説マップ、バーの下は意図的に数値なし、`_slide` 版）。

## 3. 多重共線性（VIF）

**全変数の VIF < 5**（最大：見出し数 4.57、コードブロック数 3.81 — 記事規模と共変するが閾値内）。**7水準の曜日に共線性問題はなく、平日／週末の二値への降格は不要。**

## 4. 頑健性検証

### 4a. 外れ値除外（いいね上位1%を除外）
閾値 いいね=178、990 件を保持。ブロック1 R² 0.207 → **0.191**、ブロック2 R² 0.278 → **0.258**、ΔR² 0.071 → **0.068**。分解は外れ値に対して**頑健**。

### 4b. 分位点回帰（τ = 0.5 / τ = 0.9）
- **外部リンク数：** τ=0.5 **−0.01** / τ=0.9 **−0.08**（95% CI [−0.27, 0.12]、0 を含む；上位層の有効標本 n = 103）。**教授の上位層での外部リンク増幅（0.10 → 0.52）は複製されない** — AI コーディング記事では、外部リンクは `python` コーパスのような上位層の品質シグナルではない。
- **上位層での増幅は別の変数に現れる：** 見出し数 +0.11 → **+0.49**、フォロワー数 +0.29 → **+0.71**、コードブロック数 −0.13 → **−0.33** が τ=0.9 で強まる。すなわち高いいね記事は構成と著者影響力に敏感であり、現象は構造的に複製されるがレバーが異なる。

図：`figures/fig_quantile_link.png`（外部リンク係数、τ=0.5 vs 0.9）。

### 4c. ロジスティック回帰（いいね = 0 vs ≥ 1）
ゼロ 377 / 正 623；事象数 ≫ 10 × 予測変数数のため、**降格でない正式な結果**。標準化係数と教授の符号の対照：

| 変数 | 本研究 β | 教授 | 同符号? |
|---|---|---|---|
| 見出し数 | +0.16（n.s.） | +0.34 | ✓ |
| コードブロック数 | −0.08（n.s.） | −0.29 | ✓ |
| タグ数 | +0.09（n.s.） | +0.25 | ✓ |
| フォロワー数 | **+0.39**（p<.001） | +0.18 | ✓ |

4符号すべて一致；多くは弱め（見出し・コード・タグは有意でない）、フォロワー数のみ強い。ほかに有意かつ正：article_age_days +0.40、log(body_length) +0.32、画像数 +0.34。

## 5. 比較表（本研究 vs 教授ベースライン）

| 指標 | 教授ベースライン | 本研究 |
|---|---|---|
| ブロック1 R²（外的要因のみ） | 0.029 | 0.207 |
| ブロック2 R²（内容特徴追加後） | 0.110 | 0.278 |
| ΔR²（内容の追加寄与） | 0.081 | 0.071 |
| 偏F検定 | F(8,987)=11.3, p≈2e-15 | F(6,982)=16.10, p=9.85e-18 |
| 未説明部分 | 約89% | 約72% |
| 分位点回帰 外部リンクβ（中央値/上位） | 0.10 / 0.52 | −0.01 / −0.08 |
| ロジスティック 見出し数β | +0.34 | +0.16 |
| ロジスティック コードブロック数β | −0.29 | −0.08 |
| ロジスティック タグ数β | +0.25 | +0.09 |
| ロジスティック フォロワー数β | +0.18 | +0.39 |

図：`figures/fig_likes_distribution.png`（いいね数分布：生 vs log）。

## 6. 限界（Limitations）

1. **観察データ — 因果的主張は不可。** すべて関連性の表現（「関連する」）であり、「効く／導く」のような因果表現は用いない。
2. **コーパス範囲の限定：** Qiita のみ、上記9タグのみ、`created_at >= 2025-01-01` のみ。
3. **ΔR² は内容寄与の保守的（下限）推定：** ブロック1を先に投入するため、外的要因と内容で共有される分散はすべて外的要因に帰属される。
4. **初期拡散は不採用：** 初期いいね／拡散は最終いいねの「途中経過」であって原因ではなく、説明変数とすると媒介変数問題を生じる。`created_at` と `fetched_at` は、将来のスナップショット式媒介分析の接続点として保持している。
5. **ブロック1は教授と直接比較できない：** 本研究のブロック1 R²（0.207）は教授（0.029）を大きく上回るが、主因は (a) 本コーパスでフォロワー数の影響がはるかに大きいこと（真の領域差）、(b) 教授のモデルにない `article_age_days`（β = +0.27、R² の約7%）を含めたことである。**`article_age_days` の採用は引き続き教授への確認を要する**；これは露出時間の機械的統制であり、除外した「初期拡散」とは性質が異なる。
6. **外部リンクの異質性は非複製：** 推定誤差ではなく実質的な領域差。
7. **係数の尺度：** 線形／分位点の β は半標準化（予測変数は z 標準化、目的変数は生の log(1+likes) 尺度）；教授の外部リンク β との絶対値比較は定性的に読むべき（教授の標準化手法は不明）。R² / ΔR² とロジスティックの比較はこの影響を受けない。
8. **フォロワー数は到達度の指標であり、実力ではない。** これはオーディエンス／評判の蓄積（ストック）であって、著者のコーディング技能や*この記事*の品質の指標ではない。本所見は「著者の到達度が最強の関連要因」と読むべきであり、「著者の実力がより重要」ではない。（フォロワー自体が過去の良質な仕事の上に築かれている可能性はあるが、その因果連鎖は本研究では未検証。）
9. **コーパスの偏り：** ClaudeCode が標本の約 68%（母集団を忠実に反映）であり、結論は主に Claude Code 関連の執筆を代表する；`tag_count` は Qiita の5タグ上限による天井効果をもち、変動が限定的。

## 7. 本コーパスの設計上の利点

9タグはいずれも2024年中頃以降に登場したツールであるため、記事の年齢は自然に圧縮され、**露出時間の交絡が `python` コーパス全体より同質的**である — これにより、内容特徴と外的要因の分離が教授の基準コーパスよりも明瞭になる。

## 8. 再現性

- シード `20250101`；母集団 8,242 → 無作為抽出 1,000。
- データ：`data/raw/articles.jsonl`（生、gitignore）、`data/features.csv`（特徴量表）、`data/sample_frame.json`（抽出記録）。
- 分析：`analysis/main.ipynb`（実行済み）、`reports/main.html`、`reports/phase3_results.json`、`reports/figures/`。
- 環境：Docker `python:3.12-slim` + `.venv`；バージョン固定は `requirements.txt`（numpy 2.4.6 / pandas 3.0.3 / scipy 1.17.1 / statsmodels 0.14.6 / matplotlib 3.10.9）。
- すべてローカル実行；統計モデルは statsmodels に固定；目的変数に基づく標本選択なし。
