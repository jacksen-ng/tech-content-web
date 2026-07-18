"""LMG relative-importance decomposition for the Phase 3 hierarchical regression.

Rebuilds the exact Phase 3 design matrix from data/features.csv, hard-verifies the
Block 1 / Block 2 R-squared against reports/phase3_results.json, then averages the
incremental R-squared over all predictor orderings (LMG) to split Block 1's R-squared
across its four predictor groups and Block 2's delta R-squared across its six
variables (Block 1 always included). Writes reports/lmg_results.json.
"""

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "features.csv"
PHASE3_PATH = PROJECT_ROOT / "reports" / "phase3_results.json"
OUTPUT_PATH = PROJECT_ROOT / "reports" / "lmg_results.json"

HOUR_LEVELS = ["morning", "afternoon", "evening", "late_night"]
WEEKDAY_LEVELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

BLOCK1_GROUPS = {
    "followers": ["followers_log_z"],
    "age": ["age_z"],
    "hour": ["hour_afternoon", "hour_evening", "hour_late_night"],
    "weekday": ["wd_Tue", "wd_Wed", "wd_Thu", "wd_Fri", "wd_Sat", "wd_Sun"],
}
BLOCK2_VARS = ["body_log_z", "code_z", "heading_z", "link_z", "image_z", "tag_z"]

VERIFY_TOLERANCE = 1e-6
SUM_TOLERANCE = 1e-9


def zscore(series):
    """Standardize a continuous predictor with the sample standard deviation."""
    return (series - series.mean()) / series.std(ddof=1)


def build_design(df):
    """Return the outcome vector and named predictor columns per the Phase 3 spec."""
    y = np.log1p(df["likes_count"].to_numpy(dtype=float))
    cols = {}
    cols["followers_log_z"] = zscore(df["followers_log"]).to_numpy()
    cols["age_z"] = zscore(df["article_age_days"]).to_numpy()
    unknown_hours = set(df["post_hour_band"].unique()) - set(HOUR_LEVELS)
    if unknown_hours:
        raise ValueError(f"Unknown post_hour_band levels: {sorted(unknown_hours)}")
    unknown_weekdays = set(df["post_weekday"].unique()) - set(WEEKDAY_LEVELS)
    if unknown_weekdays:
        raise ValueError(f"Unknown post_weekday levels: {sorted(unknown_weekdays)}")
    for level in HOUR_LEVELS[1:]:
        cols[f"hour_{level}"] = (df["post_hour_band"] == level).to_numpy(dtype=float)
    for level in WEEKDAY_LEVELS[1:]:
        cols[f"wd_{level}"] = (df["post_weekday"] == level).to_numpy(dtype=float)
    cols["body_log_z"] = zscore(np.log(df["body_length"].astype(float))).to_numpy()
    cols["code_z"] = zscore(df["code_block_count"]).to_numpy()
    cols["heading_z"] = zscore(df["heading_count"]).to_numpy()
    cols["link_z"] = zscore(df["link_count"]).to_numpy()
    cols["image_z"] = zscore(df["image_count"]).to_numpy()
    cols["tag_z"] = zscore(df["tag_count"]).to_numpy()
    return y, cols


def r_squared(y, matrix):
    """Return the OLS R-squared of y on an intercept plus the given columns."""
    n = len(y)
    X = np.column_stack([np.ones(n)] + matrix) if matrix else np.ones((n, 1))
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    sst = np.sum((y - y.mean()) ** 2)
    return 1.0 - np.sum(resid**2) / sst


def lmg(y, cols, unit_names, unit_columns, base_columns):
    """Average each unit's incremental R-squared over all orderings of the units."""
    cache = {}

    def r2_for(subset):
        key = frozenset(subset)
        if key not in cache:
            selected = list(base_columns)
            for name in subset:
                selected.extend(unit_columns[name])
            cache[key] = r_squared(y, [cols[c] for c in selected])
        return cache[key]

    contributions = {name: 0.0 for name in unit_names}
    orderings = list(itertools.permutations(unit_names))
    for ordering in orderings:
        included = []
        for name in ordering:
            before = r2_for(included)
            included.append(name)
            contributions[name] += r2_for(included) - before
    return {name: total / len(orderings) for name, total in contributions.items()}


def verify_reconstruction(block1_r2, block2_r2, reference):
    """Fail hard when the rebuilt design matrix drifts from the Phase 3 results."""
    delta1 = abs(block1_r2 - reference["block1_r2"])
    delta2 = abs(block2_r2 - reference["block2_r2"])
    if delta1 > VERIFY_TOLERANCE or delta2 > VERIFY_TOLERANCE:
        raise SystemExit(
            f"Design matrix does NOT reproduce phase3 results: "
            f"block1 {block1_r2:.8f} vs {reference['block1_r2']:.8f}, "
            f"block2 {block2_r2:.8f} vs {reference['block2_r2']:.8f}"
        )


def verify_lmg_sum(name, contributions, target):
    """Fail hard when a block's LMG contributions do not telescope to its R²."""
    residual = abs(sum(contributions.values()) - target)
    if residual > SUM_TOLERANCE:
        raise SystemExit(
            f"LMG contributions for {name} sum to {sum(contributions.values()):.12f}, "
            f"expected {target:.12f} (residual {residual:.2e})"
        )


def main():
    """Compute the LMG decomposition and write reports/lmg_results.json."""
    df = pd.read_csv(DATA_PATH)
    reference = json.loads(PHASE3_PATH.read_text(encoding="utf-8"))["hierarchical"]
    y, cols = build_design(df)

    block1_columns = [c for group in BLOCK1_GROUPS.values() for c in group]
    block1_r2 = r_squared(y, [cols[c] for c in block1_columns])
    block2_r2 = r_squared(y, [cols[c] for c in block1_columns + BLOCK2_VARS])
    verify_reconstruction(block1_r2, block2_r2, reference)
    delta_r2 = block2_r2 - block1_r2

    block1_lmg = lmg(y, cols, list(BLOCK1_GROUPS), BLOCK1_GROUPS, [])
    block2_lmg = lmg(
        y, cols, BLOCK2_VARS, {v: [v] for v in BLOCK2_VARS}, block1_columns
    )
    verify_lmg_sum("block1", block1_lmg, block1_r2)
    verify_lmg_sum("block2", block2_lmg, delta_r2)

    output = {
        "method": (
            "LMG relative importance: incremental R-squared averaged over all "
            "orderings; Block 1 over its four predictor groups, Block 2 over its "
            "six variables with Block 1 always included"
        ),
        "n": int(len(df)),
        "verification": {
            "block1_r2": block1_r2,
            "block2_r2": block2_r2,
            "reference_block1_r2": reference["block1_r2"],
            "reference_block2_r2": reference["block2_r2"],
            "tolerance": VERIFY_TOLERANCE,
        },
        "block1": {
            "r2": block1_r2,
            "groups": {
                name: {"r2_points": value, "share_of_block": value / block1_r2}
                for name, value in sorted(block1_lmg.items(), key=lambda kv: -kv[1])
            },
            "lmg_sum": sum(block1_lmg.values()),
        },
        "block2": {
            "delta_r2": delta_r2,
            "variables": {
                name: {"r2_points": value, "share_of_block": value / delta_r2}
                for name, value in sorted(block2_lmg.items(), key=lambda kv: -kv[1])
            },
            "lmg_sum": sum(block2_lmg.values()),
        },
    }
    OUTPUT_PATH.write_text(
        json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
