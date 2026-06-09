# %% [markdown]
# # Phase 3 統計分析 — Qiita AI コーディング領域における「いいね数」分散分解
#
# 教授の階層的重回帰の枠組みを踏襲し、外的要因（ブロック1）と内容特徴（ブロック2）
# の寄与を分解する。目的は分散分解であって予測ではない。モデルは statsmodels の
# 線形階層回帰に固定する。
#
# 本文は中国語の対話用に整理しているが、教授提出用の図表の軸ラベルと比較表は日本語。
#
# 主要な前処理の取り決め:
# - 目的変数 y = log(1 + likes_count)
# - 連続変数は z 標準化（標準化係数として教授の β と比較可能にする）
# - followers は log(1+x)、body_length は log（103万字の外れ値が標準化を支配するため）
# - その他の計数特徴（コードブロック/見出し/リンク/画像/タグ）は生の計数
# - カテゴリ変数（投稿時間帯=参照:午前、曜日=参照:月）はダミー化（標準化しない）

# %%
import json
import os

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.regression.quantile_regression import QuantReg
from statsmodels.stats.outliers_influence import variance_inflation_factor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    import japanize_matplotlib  # noqa: F401
except Exception:
    pass

FEATURES_CSV = "data/features.csv"
FIG_DIR = "reports/figures"
RESULTS_JSON = "reports/phase3_results.json"
COMPARISON_MD = "reports/phase3_comparison.md"

if not os.path.exists(FEATURES_CSV):
    parent = os.path.abspath(os.path.join(os.getcwd(), os.pardir))
    if os.path.exists(os.path.join(parent, FEATURES_CSV)):
        os.chdir(parent)

os.makedirs(FIG_DIR, exist_ok=True)

JP_LABELS = {
    "followers_log_z": "フォロワー数(log)",
    "age_z": "記事経過日数",
    "body_log_z": "本文長(log)",
    "code_z": "コードブロック数",
    "heading_z": "見出し数",
    "link_z": "外部リンク数",
    "image_z": "画像数",
    "tag_z": "タグ数",
    "hour_afternoon": "投稿時間帯:午後",
    "hour_evening": "投稿時間帯:夜",
    "hour_late_night": "投稿時間帯:深夜",
    "wd_Tue": "曜日:火",
    "wd_Wed": "曜日:水",
    "wd_Thu": "曜日:木",
    "wd_Fri": "曜日:金",
    "wd_Sat": "曜日:土",
    "wd_Sun": "曜日:日",
}

df = pd.read_csv(FEATURES_CSV)
N = len(df)
results = {"n": N}
print(f"loaded {N} rows from {FEATURES_CSV}")


# %% [markdown]
# ## 1. 記述統計
# いいね数の偏りとゼロ赞比率（ロジスティック回帰の可行性を決める）を中心に確認する。

# %%
df["likes_log"] = np.log1p(df["likes_count"])
zero_ratio = float((df["likes_count"] == 0).mean())

summary_cols = [
    "likes_count", "followers_count", "article_age_days", "body_length",
    "code_block_count", "heading_count", "link_count", "image_count", "tag_count",
]
print(df[summary_cols].describe().T[["mean", "std", "min", "50%", "max"]])
print(f"\nzero-likes ratio : {zero_ratio:.3f}")
print(f"likes mean/median: {df['likes_count'].mean():.2f} / {df['likes_count'].median():.0f}")

results["descriptive"] = {
    "zero_likes_ratio": zero_ratio,
    "likes_mean": float(df["likes_count"].mean()),
    "likes_median": float(df["likes_count"].median()),
    "likes_max": int(df["likes_count"].max()),
}

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].hist(df["likes_count"], bins=60, color="#4C78A8")
axes[0].set_title("いいね数の分布（生）")
axes[0].set_xlabel("いいね数")
axes[0].set_ylabel("記事数")
axes[1].hist(df["likes_log"], bins=40, color="#F58518")
axes[1].set_title("いいね数の分布（log(1+x)）")
axes[1].set_xlabel("log(1 + いいね数)")
axes[1].set_ylabel("記事数")
fig.tight_layout()
fig.savefig(f"{FIG_DIR}/fig_likes_distribution.png", dpi=120)
plt.close(fig)
print(f"saved {FIG_DIR}/fig_likes_distribution.png")


# %% [markdown]
# ## 2. 計画行列の構築
# 連続変数を z 標準化し、カテゴリ変数をダミー化する関数を定義する。外れ値除外の
# 頑健性検証でも同じ関数を部分標本に対して再利用する。

# %%
def zscore(series):
    series = series.astype(float)
    return (series - series.mean()) / series.std(ddof=1)


def build_design(frame):
    design = pd.DataFrame(index=frame.index)
    design["y"] = np.log1p(frame["likes_count"].astype(float))
    design["followers_log_z"] = zscore(frame["followers_log"])
    design["age_z"] = zscore(frame["article_age_days"])
    design["body_log_z"] = zscore(np.log(frame["body_length"].astype(float)))
    design["code_z"] = zscore(frame["code_block_count"])
    design["heading_z"] = zscore(frame["heading_count"])
    design["link_z"] = zscore(frame["link_count"])
    design["image_z"] = zscore(frame["image_count"])
    design["tag_z"] = zscore(frame["tag_count"])

    hour_cat = pd.Categorical(
        frame["post_hour_band"],
        categories=["morning", "afternoon", "evening", "late_night"],
    )
    wd_cat = pd.Categorical(
        frame["post_weekday"],
        categories=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    )
    hour_d = pd.get_dummies(hour_cat, prefix="hour", drop_first=True).astype(float)
    wd_d = pd.get_dummies(wd_cat, prefix="wd", drop_first=True).astype(float)
    hour_d.index = frame.index
    wd_d.index = frame.index
    design = pd.concat([design, hour_d, wd_d], axis=1)

    block1 = ["followers_log_z", "age_z"] + list(hour_d.columns) + list(wd_d.columns)
    block2 = ["body_log_z", "code_z", "heading_z", "link_z", "image_z", "tag_z"]
    return design, block1, block2


def fit_ols(design, cols):
    X = sm.add_constant(design[cols].astype(float))
    return sm.OLS(design["y"].astype(float), X).fit()


design, BLOCK1, BLOCK2 = build_design(df)
print(f"Block 1 columns ({len(BLOCK1)}): {BLOCK1}")
print(f"Block 2 columns ({len(BLOCK2)}): {BLOCK2}")


# %% [markdown]
# ## 3. 階層的重回帰
# Step 1 でブロック1（外的要因）のみ、Step 2 でブロック2（内容特徴）を追加し、
# ΔR² の偏 F 検定を行う。

# %%
m1 = fit_ols(design, BLOCK1)
m2 = fit_ols(design, BLOCK1 + BLOCK2)
r2_1, r2_2 = float(m1.rsquared), float(m2.rsquared)
delta_r2 = r2_2 - r2_1
df_num = len(BLOCK2)
df_den = int(m2.df_resid)
partial_F = (delta_r2 / df_num) / ((1 - r2_2) / df_den)
p_value = float(stats.f.sf(partial_F, df_num, df_den))

print(f"Block1 R²       : {r2_1:.4f}")
print(f"Block2 R²       : {r2_2:.4f}")
print(f"ΔR²             : {delta_r2:.4f}")
print(f"partial F       : F({df_num},{df_den})={partial_F:.2f}, p={p_value:.3e}")
print(f"unexplained     : {(1 - r2_2) * 100:.1f}%")

results["hierarchical"] = {
    "block1_r2": r2_1,
    "block2_r2": r2_2,
    "delta_r2": delta_r2,
    "partial_F": partial_F,
    "df_num": df_num,
    "df_den": df_den,
    "p_value": p_value,
    "unexplained": 1 - r2_2,
}


# %% [markdown]
# ## 4. 係数と 95% 信頼区間（フルモデル）
# 連続変数の係数は標準化係数、ダミーは参照水準に対する効果（log いいね単位）。

# %%
def coef_table(model):
    ci = model.conf_int()
    records = {}
    for name in model.params.index:
        records[name] = {
            "coef": float(model.params[name]),
            "ci_low": float(ci.loc[name, 0]),
            "ci_high": float(ci.loc[name, 1]),
            "p": float(model.pvalues[name]),
        }
    return records


coefs = coef_table(m2)
results["coefficients_full"] = coefs
for name, rec in coefs.items():
    if name == "const":
        continue
    print(f"  {name:18s} β={rec['coef']:+.3f}  95%CI[{rec['ci_low']:+.3f}, {rec['ci_high']:+.3f}]  p={rec['p']:.3f}")

plot_names = [c for c in (BLOCK1 + BLOCK2) if c in coefs]
plot_names = sorted(plot_names, key=lambda c: coefs[c]["coef"])
ys = np.arange(len(plot_names))
points = [coefs[c]["coef"] for c in plot_names]
lowers = [coefs[c]["coef"] - coefs[c]["ci_low"] for c in plot_names]
uppers = [coefs[c]["ci_high"] - coefs[c]["coef"] for c in plot_names]
labels = [JP_LABELS.get(c, c) for c in plot_names]

fig, ax = plt.subplots(figsize=(8, 7))
ax.errorbar(points, ys, xerr=[lowers, uppers], fmt="o", color="#4C78A8", ecolor="#9ecae1", capsize=3)
ax.axvline(0, color="grey", linewidth=1, linestyle="--")
ax.set_yticks(ys)
ax.set_yticklabels(labels)
ax.set_xlabel("標準化係数（log いいね数を目的変数）")
ax.set_title("フルモデルの係数と 95% 信頼区間")
fig.tight_layout()
fig.savefig(f"{FIG_DIR}/fig_coefficients.png", dpi=120)
plt.close(fig)
print(f"saved {FIG_DIR}/fig_coefficients.png")


# %% [markdown]
# ## 5. 多重共線性（VIF）
# 全変数の VIF を算出し、5 を超えるものを標注する。

# %%
Xv = sm.add_constant(design[BLOCK1 + BLOCK2].astype(float))
vif = {}
for i, col in enumerate(Xv.columns):
    if col == "const":
        continue
    vif[col] = float(variance_inflation_factor(Xv.values, i))
vif_sorted = dict(sorted(vif.items(), key=lambda kv: -kv[1]))
for col, value in vif_sorted.items():
    flag = "  <-- >5" if value > 5 else ""
    print(f"  {col:18s} VIF={value:6.2f}{flag}")

results["vif"] = vif_sorted
results["vif_over_5"] = [c for c, v in vif_sorted.items() if v > 5]


# %% [markdown]
# ## 6a. 頑健性 — 外れ値除外（いいね上位 1% を除外して再推定）

# %%
q99 = float(df["likes_count"].quantile(0.99))
sub = df[df["likes_count"] <= q99].reset_index(drop=True)
design_s, B1s, B2s = build_design(sub)
m1s = fit_ols(design_s, B1s)
m2s = fit_ols(design_s, B1s + B2s)
r2_1s, r2_2s = float(m1s.rsquared), float(m2s.rsquared)
delta_r2s = r2_2s - r2_1s

print(f"threshold (99th pct likes) : {q99:.0f}; kept {len(sub)} of {N}")
print(f"Block1 R² : {r2_1:.4f} -> {r2_1s:.4f}")
print(f"Block2 R² : {r2_2:.4f} -> {r2_2s:.4f}")
print(f"ΔR²       : {delta_r2:.4f} -> {delta_r2s:.4f}")

results["robust_outlier"] = {
    "threshold": q99,
    "n_kept": int(len(sub)),
    "block1_r2": r2_1s,
    "block2_r2": r2_2s,
    "delta_r2": delta_r2s,
}


# %% [markdown]
# ## 6b. 頑健性 — 分位点回帰（τ=0.5 と τ=0.9）
# 外部リンク数の係数が教授の階層異質性（中央値 0.10 → 上位 0.52）を再現するかを確認。

# %%
Xq = sm.add_constant(design[BLOCK1 + BLOCK2].astype(float))
yq = design["y"].astype(float)
qr50 = QuantReg(yq, Xq).fit(q=0.5)
qr90 = QuantReg(yq, Xq).fit(q=0.9)

link50 = float(qr50.params["link_z"])
link90 = float(qr90.params["link_z"])
ci90 = qr90.conf_int().loc["link_z"]
upper_tail_n = int((df["likes_count"] >= df["likes_count"].quantile(0.9)).sum())

print(f"link_z β  τ=0.5 : {link50:+.3f}")
print(f"link_z β  τ=0.9 : {link90:+.3f}  95%CI[{ci90[0]:+.3f}, {ci90[1]:+.3f}]")
print(f"upper-tail effective obs (likes >= 90th pct): {upper_tail_n}")

results["quantile"] = {
    "link_tau0_5": link50,
    "link_tau0_9": link90,
    "link_tau0_9_ci": [float(ci90[0]), float(ci90[1])],
    "upper_tail_n": upper_tail_n,
    "tau0_5_all": {k: float(v) for k, v in qr50.params.items()},
    "tau0_9_all": {k: float(v) for k, v in qr90.params.items()},
}

fig, ax = plt.subplots(figsize=(6, 4))
xs = [0, 1]
vals = [link50, link90]
errs = [[link50 - float(qr50.conf_int().loc["link_z"][0]), link90 - float(ci90[0])],
        [float(qr50.conf_int().loc["link_z"][1]) - link50, float(ci90[1]) - link90]]
ax.errorbar(xs, vals, yerr=errs, fmt="o-", color="#4C78A8", capsize=4)
ax.set_xticks(xs)
ax.set_xticklabels(["τ=0.5（中央値層）", "τ=0.9（上位層）"])
ax.set_ylabel("外部リンク数の標準化係数")
ax.set_title("分位点回帰：外部リンク数の階層異質性")
ax.axhline(0, color="grey", linewidth=1, linestyle="--")
fig.tight_layout()
fig.savefig(f"{FIG_DIR}/fig_quantile_link.png", dpi=120)
plt.close(fig)
print(f"saved {FIG_DIR}/fig_quantile_link.png")


# %% [markdown]
# ## 6c. 頑健性 — ロジスティック回帰（いいね 0 vs ≥1）

# %%
y_bin = (df["likes_count"] >= 1).astype(int)
Xl = sm.add_constant(design[BLOCK1 + BLOCK2].astype(float))
logit = sm.Logit(y_bin, Xl).fit(disp=0)
n_zero = int((y_bin == 0).sum())
n_pos = int((y_bin == 1).sum())
n_pred = len(BLOCK1 + BLOCK2)
feasible = min(n_zero, n_pos) >= 10 * n_pred

print(f"events: zero={n_zero}, pos={n_pos}; predictors={n_pred}; feasible(>=10x)={feasible}")
for name in ["heading_z", "code_z", "tag_z", "followers_log_z"]:
    print(f"  {name:18s} β={float(logit.params[name]):+.3f}")

results["logistic"] = {
    "n_zero": n_zero,
    "n_pos": n_pos,
    "feasible": bool(feasible),
    "coefficients": coef_table(logit),
}


# %% [markdown]
# ## 7. 比較表（本研究 vs 教授ベースライン）

# %%
prof = {
    "block1_r2": "0.029",
    "block2_r2": "0.110",
    "delta_r2": "0.081",
    "partial_F": "F(8,987)=11.3, p≈2e-15",
    "unexplained": "約89%",
    "quantile_link": "0.10 / 0.52",
    "logit_heading": "+0.34",
    "logit_code": "-0.29",
    "logit_tag": "+0.25",
    "logit_followers": "+0.18",
}
lp = results["logistic"]["coefficients"]
comp_rows = [
    ("ブロック1 R²（外的要因のみ）", prof["block1_r2"], f"{r2_1:.3f}"),
    ("ブロック2 R²（内容特徴追加後）", prof["block2_r2"], f"{r2_2:.3f}"),
    ("ΔR²（内容の追加寄与）", prof["delta_r2"], f"{delta_r2:.3f}"),
    ("偏F検定", prof["partial_F"], f"F({df_num},{df_den})={partial_F:.2f}, p={p_value:.2e}"),
    ("未説明部分", prof["unexplained"], f"約{(1 - r2_2) * 100:.0f}%"),
    ("分位点回帰 外部リンクβ（中央値/上位）", prof["quantile_link"], f"{link50:.2f} / {link90:.2f}"),
    ("ロジスティック 見出し数β", prof["logit_heading"], f"{lp['heading_z']['coef']:+.2f}"),
    ("ロジスティック コードブロック数β", prof["logit_code"], f"{lp['code_z']['coef']:+.2f}"),
    ("ロジスティック タグ数β", prof["logit_tag"], f"{lp['tag_z']['coef']:+.2f}"),
    ("ロジスティック フォロワー数β", prof["logit_followers"], f"{lp['followers_log_z']['coef']:+.2f}"),
]
comp_md = "| 指標 | 教授ベースライン | 本研究 |\n|---|---|---|\n"
comp_md += "\n".join(f"| {a} | {b} | {c} |" for a, b, c in comp_rows) + "\n"
with open(COMPARISON_MD, "w", encoding="utf-8") as handle:
    handle.write(comp_md)
print(comp_md)

results["comparison_rows"] = [{"metric": a, "professor": b, "this_study": c} for a, b, c in comp_rows]


# %% [markdown]
# ## 8. 結果の保存

# %%
def _native(obj):
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return str(obj)


with open(RESULTS_JSON, "w", encoding="utf-8") as handle:
    json.dump(results, handle, ensure_ascii=False, indent=2, default=_native)
print(f"saved {RESULTS_JSON}")
print("Phase 3 analysis complete.")
