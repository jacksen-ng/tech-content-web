"""Create within-block LMG breakdown charts from reports/lmg_results.json.

Default run writes the report figure (white background, Japanese title); pass
--slide to write the presentation variant (transparent background, no title).
Significance and direction flags are derived from reports/phase3_results.json
(dummy-level p-values per Block 1 group, coefficient sign and p-value per
Block 2 variable), never hardcoded, so a rerun of the pipeline cannot leave
stale annotations on the chart.
"""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt

from chart_style import configure_font, font_arguments, save_variant

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = PROJECT_ROOT / "reports" / "lmg_results.json"
PHASE3_PATH = PROJECT_ROOT / "reports" / "phase3_results.json"
REPORT_OUTPUT_PATH = PROJECT_ROOT / "reports" / "figures" / "fig_variance_breakdown.png"
SLIDE_OUTPUT_PATH = PROJECT_ROOT / "reports" / "figures" / "fig_variance_breakdown_slide.png"

SIGNIFICANCE_ALPHA = 0.05
BLOCK1_MEMBERS = {
    "followers": ["followers_log_z"],
    "age": ["age_z"],
    "hour": ["hour_afternoon", "hour_evening", "hour_late_night"],
    "weekday": ["wd_Tue", "wd_Wed", "wd_Thu", "wd_Fri", "wd_Sat", "wd_Sun"],
}
BLOCK1_LABELS = {
    "followers": "フォロワー数",
    "age": "記事経過日数",
    "hour": "投稿時間帯",
    "weekday": "曜日",
}
BLOCK2_LABELS = {
    "body_log_z": "本文長",
    "code_z": "コードブロック数",
    "heading_z": "見出し数",
    "link_z": "外部リンク数",
    "image_z": "画像数",
    "tag_z": "タグ数",
}
NS_COLOR = "#94A3B8"
NEGATIVE_COLOR = "#DC2626"
TEXT_COLOR = "#0F172A"
MUTED_COLOR = "#475569"


def derive_flag(coefficients, members):
    """Return 'ns', 'negative', or None from the fitted coefficients of members."""
    entries = [coefficients[member] for member in members]
    if all(entry["p"] >= SIGNIFICANCE_ALPHA for entry in entries):
        return "ns"
    if len(entries) == 1 and entries[0]["coef"] < 0:
        return "negative"
    return None


def build_rows(units, labels, coefficients, members_of):
    """Return chart rows sorted by descending share with derived flags."""
    rows = [
        (
            labels[key],
            round(unit["share_of_block"] * 100, 1),
            derive_flag(coefficients, members_of(key)),
        )
        for key, unit in units.items()
    ]
    rows.sort(key=lambda row: -row[1])
    total = round(sum(share for _, share, _ in rows), 1)
    if total != 100.0:
        raise ValueError(f"Rounded shares must total 100.0 within a block, got {total}")
    return rows


def load_panels():
    """Return the two panels' rows with one-decimal shares and the sample size."""
    with RESULTS_PATH.open(encoding="utf-8") as handle:
        results = json.load(handle)
    with PHASE3_PATH.open(encoding="utf-8") as handle:
        coefficients = json.load(handle)["coefficients_full"]

    block1 = results["block1"]
    block2 = results["block2"]
    panels = [
        {
            "heading": f"外的要因 {block1['r2'] * 100:.1f}% の内訳",
            "color": "#2563EB",
            "rows": build_rows(
                block1["groups"], BLOCK1_LABELS, coefficients,
                lambda key: BLOCK1_MEMBERS[key],
            ),
        },
        {
            "heading": f"内容構造の追加寄与 {block2['delta_r2'] * 100:.1f}% の内訳",
            "color": "#0F766E",
            "rows": build_rows(
                block2["variables"], BLOCK2_LABELS, coefficients,
                lambda key: [key],
            ),
        },
    ]
    return panels, results["n"]


def draw_panel(axis, panel):
    """Draw one within-block share panel as labeled horizontal bars."""
    rows = panel["rows"]
    positions = list(range(len(rows)))[::-1]
    for position, (label, share, flag) in zip(positions, rows):
        color = NS_COLOR if flag == "ns" else panel["color"]
        axis.barh(position, share, height=0.62, color=color)
        value_color = MUTED_COLOR if flag == "ns" else TEXT_COLOR
        axis.text(share + 1.2, position, f"{share:.1f}%", va="center", fontsize=12, fontweight="bold", color=value_color, **font_arguments())
        if flag == "ns":
            axis.text(share + 9.5, position, "有意でない", va="center", fontsize=10.5, color=MUTED_COLOR, **font_arguments())
        if flag == "negative":
            axis.text(share + 9.5, position, "負の関連", va="center", fontsize=10.5, fontweight="bold", color=NEGATIVE_COLOR, **font_arguments())
    axis.set_yticks(positions)
    axis.set_yticklabels([label for label, _, _ in rows], fontsize=12.5, color=TEXT_COLOR, **font_arguments())
    axis.set_xlim(0, 100)
    axis.set_xticks([])
    axis.set_ylim(-0.7, len(rows) - 0.3)
    for spine in axis.spines.values():
        spine.set_visible(False)
    axis.set_title(panel["heading"], loc="left", fontsize=14, fontweight="bold", color=TEXT_COLOR, pad=12, **font_arguments())


def plot_panels(panels, sample_size, slide):
    """Draw and save the two-panel breakdown figure for the requested variant."""
    figure, axes = plt.subplots(
        2, 1, figsize=(14, 8), facecolor="white", height_ratios=[4, 6]
    )
    figure.subplots_adjust(top=0.86 if slide else 0.8, bottom=0.1, left=0.14, right=0.95, hspace=0.55)
    for axis, panel in zip(axes, panels):
        draw_panel(axis, panel)

    if not slide:
        figure.suptitle("「いいね数」分散のブロック内相対重要度（LMG法）", x=0.06, y=0.965, ha="left", fontsize=20, fontweight="bold", color=TEXT_COLOR, **font_arguments())
        figure.text(0.06, 0.915, f"決定係数の増分を投入順序に対して平均（LMG法）。割合は各ブロック内で合計100%。n = {sample_size:,}", ha="left", fontsize=11, color=MUTED_COLOR, **font_arguments())
    figure.text(0.95, 0.02, "注：割合は各ブロックの説明分散に占める大きさであり、関連の向きは含まない。", ha="right", va="bottom", fontsize=9.5, color=MUTED_COLOR, **font_arguments())

    output_path = save_variant(figure, REPORT_OUTPUT_PATH, SLIDE_OUTPUT_PATH, slide)
    plt.close(figure)
    return output_path


def main():
    """Generate the requested chart variant and print its output path."""
    slide = "--slide" in sys.argv[1:]
    configure_font()
    panels, sample_size = load_panels()
    output_path = plot_panels(panels, sample_size, slide)
    print(f"saved {output_path}")


if __name__ == "__main__":
    main()
