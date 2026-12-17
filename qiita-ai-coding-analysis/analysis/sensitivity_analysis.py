"""Compare the Qiita article-level OLS models with and without follower count."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.regression.linear_model import OLS

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    "post_hour_band": ["morning", "afternoon", "evening", "late_night"],
    "post_weekday": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
}
TERMS = [
    "followers_log", "article_age_days", "body_length", "code_block_count",
    "heading_count", "link_count", "image_count", "tag_count",
]


def summarize(y, design):
    """Use the same conventional OLS t intervals as the main model."""
    model = OLS(y, design, missing="raise").fit()
    if model.model.rank != design.shape[1]:
        raise ValueError("Design matrix is rank deficient")
    ci = model.conf_int(alpha=0.05)
    estimates = {}
    for term in TERMS:
        if term in design:
            estimates[term] = {
                "estimate": round(float(model.params[term]), 8),
                "ci95": [round(float(v), 8) for v in ci.loc[term]],
                "p_two_sided": float(f"{model.pvalues[term]:.8g}"),
            }
    return {
        "n": int(model.nobs), "df_resid": int(model.df_resid),
        "r_squared": round(float(model.rsquared), 8), "coefficients": estimates,
    }


def compare(df):
    if df.id.isna().any() or not df.id.is_unique:
        raise ValueError("Expected one record per article ID")
    numeric = df[TERMS + ["likes_count", "followers_count"]].astype(float)
    if not np.isfinite(numeric).all().all() or (numeric < 0).any().any():
        raise ValueError("Counts, transformed values and ages must be finite and nonnegative")
    if (df.body_length < 100).any():
        raise ValueError("Use the filtered features.csv from the main analysis")
    if not np.allclose(np.log1p(df.followers_count), df.followers_log, atol=5.01e-7, rtol=0):
        raise ValueError("Unexpected followers_log transformation")
    y = np.log1p(df.likes_count.astype(float))
    values = numeric[TERMS].copy()
    values["body_length"] = np.log(values["body_length"])
    design = (values - values.mean()) / values.std(ddof=1)
    design.insert(0, "const", 1.0)
    for name, levels in CATEGORIES.items():
        if not df[name].isin(levels).all():
            raise ValueError(f"Unknown or missing category in {name}")
        # The first level is the reference category.
        for level in levels[1:]:
            design[f"{name}_{level}"] = (df[name] == level).astype(float)

    full = summarize(y, design)
    reduced = summarize(y, design.drop(columns="followers_log"))
    followers = df.followers_count
    return {
        "unit": "article",
        "followers_at_collection": {
            "min": int(followers.min()), "max": int(followers.max()),
            "mean": round(float(followers.mean()), 6), "median": float(followers.median()),
        },
        "with_followers": full,
        "without_followers": reduced,
        "r_squared_difference": round(full["r_squared"] - reduced["r_squared"], 8),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/features.csv")
    parser.add_argument("--output", type=Path, help="Write aggregate JSON here instead of stdout")
    args = parser.parse_args()
    if args.output and args.input.resolve() == args.output.resolve():
        parser.error("Input and output must be different files")
    result = compare(pd.read_csv(args.input, dtype={"id": str}))
    report = json.dumps(result, indent=2, allow_nan=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report + "\n", encoding="utf-8")
    else:
        print(report)


if __name__ == "__main__":
    main()
