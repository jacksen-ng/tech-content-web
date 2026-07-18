"""Create a variance-decomposition chart from the completed Phase 3 results.

Default run writes the report figure (white background, Japanese title); pass
--slide to write the presentation variant (transparent background, no title).
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch

import chart_style
from chart_style import configure_font, font_arguments, load_segments, save_variant

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = PROJECT_ROOT / "reports" / "phase3_results.json"
OUTPUT_PATH = PROJECT_ROOT / "reports" / "figures" / "fig_variance_decomposition.png"
SLIDE_OUTPUT_PATH = PROJECT_ROOT / "reports" / "figures" / "fig_variance_decomposition_slide.png"

INSIDE_LABEL_MIN_PCT = 15.0

SEGMENT_DETAILS = {
    "外的要因": "フォロワー数・記事経過日数・投稿時間帯・曜日",
    "内容構造の追加寄与": "本文長・見出し・コード・画像・外部リンク・タグ",
    "未説明部分": "未測定の要因・モデル外の関係・ランダムな変動",
}


def load_components():
    """Return display-ready components derived from hierarchical regression results."""
    segments, sample_size = load_segments(RESULTS_PATH)
    for segment in segments:
        segment["detail"] = SEGMENT_DETAILS[segment["label"]]
    return segments, sample_size


def draw_segment_label(axis, component, center, value):
    """Place the segment label inside wide segments, above the bar otherwise."""
    label = f"{component['label']}\n{value:.1f}%"
    if value >= INSIDE_LABEL_MIN_PCT:
        text_color = "white" if component["label"] != "未説明部分" else "#0F172A"
        axis.text(center, 0, label, ha="center", va="center", color=text_color, fontsize=15, fontweight="bold", **font_arguments())
        return
    axis.plot([center, center], [0.31, 0.5], color=component["color"], linewidth=1.2)
    axis.text(center, 0.56, label, ha="center", va="bottom", color=component["color"], fontsize=12, fontweight="bold", **font_arguments())


def plot_components(components, sample_size, slide=False):
    """Draw and save a single annotated 100-percent stacked horizontal bar."""
    figure, axis = plt.subplots(figsize=(14, 7), facecolor="white")
    figure.subplots_adjust(top=0.82, bottom=0.36, left=0.06, right=0.97)

    offset = 0.0
    for component in components:
        value = component["value"]
        axis.barh(0, value, left=offset, height=0.56, color=component["color"], edgecolor="white", linewidth=2)
        draw_segment_label(axis, component, offset + value / 2, value)
        offset += value

    axis.set_xlim(0, 100)
    axis.set_ylim(-0.9, 0.9)
    axis.set_yticks([])
    axis.set_xticks([0, 20, 40, 60, 80, 100])
    axis.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"], color="#475569")
    axis.tick_params(axis="x", length=0, pad=10)
    for spine in axis.spines.values():
        spine.set_visible(False)

    if not slide:
        figure.suptitle("Qiita AIコーディング記事の「いいね数」分散分解", x=0.06, y=0.96, ha="left", fontsize=22, fontweight="bold", color="#0F172A", **font_arguments())
    axis.set_title(f"階層的重回帰、目的変数: log(1 + いいね数)、n = {sample_size:,}", loc="left", pad=26, fontsize=12, color="#475569", **font_arguments())

    handles = [Patch(facecolor=component["color"], label=f"{component['label']}：{component['detail']}") for component in components]
    figure.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.06, 0.075), frameon=False, fontsize=11, ncol=1, handlelength=1.4, labelspacing=0.85, prop=chart_style.chart_font)
    figure.text(0.97, 0.025, "注：これは観察データに基づく関連の分解であり、因果効果を示すものではない。", ha="right", va="bottom", fontsize=9.5, color="#64748B", **font_arguments())

    output_path = save_variant(figure, OUTPUT_PATH, SLIDE_OUTPUT_PATH, slide)
    plt.close(figure)
    return output_path


def main():
    """Generate the requested chart variant and print its output path."""
    slide = "--slide" in sys.argv[1:]
    configure_font()
    components, sample_size = load_components()
    output_path = plot_components(components, sample_size, slide)
    print(f"saved {output_path}")


if __name__ == "__main__":
    main()
