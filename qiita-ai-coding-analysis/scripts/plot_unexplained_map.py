"""Create the unexplained-variance hypothesis map from the Phase 3 results.

Default run writes the report figure (white background, Japanese title); pass
--slide to write the presentation variant (transparent background, no title).
The 72.2% unexplained share cannot be decomposed numerically, so the boxes
below the bar carry qualitative hypothesis labels only — deliberately no
digits, equal widths, dashed borders.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from chart_style import configure_font, font_arguments, load_segments, save_variant

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_PATH = PROJECT_ROOT / "reports" / "phase3_results.json"
REPORT_OUTPUT_PATH = PROJECT_ROOT / "reports" / "figures" / "fig_unexplained_map.png"
SLIDE_OUTPUT_PATH = PROJECT_ROOT / "reports" / "figures" / "fig_unexplained_map_slide.png"

CONTEXT_ALPHA = 0.35
GRAY = "#94A3B8"
TEXT_COLOR = "#0F172A"
MUTED_COLOR = "#475569"

HYPOTHESES = [
    ("未測定の内容品質", "構造では捉えられない\n記事の質・著者の執筆スキル"),
    ("拡散のダイナミクス", "初期拡散・共有は媒介変数問題を\n避けるため設計上除外"),
    ("モデル外の関係", "線形モデルで捉えられない\n非線形・交互作用"),
    ("ランダムな変動", "偶然によるばらつき"),
]


def draw_bar(axis, segments):
    """Draw the context bar with the unexplained segment as the visual subject."""
    subject = segments[-1]
    offset = 0.0
    subject_start = 0.0
    for segment in segments:
        value = segment["value"]
        is_subject = segment is subject
        alpha = 1.0 if is_subject else CONTEXT_ALPHA
        axis.barh(8.4, value, left=offset, height=1.3, color=segment["color"], alpha=alpha, edgecolor="white", linewidth=2)
        center = offset + value / 2
        if is_subject:
            subject_start = offset
            axis.text(center, 8.4, f"{segment['label']} {value:.1f}%", ha="center", va="center", color=TEXT_COLOR, fontsize=14, fontweight="bold", **font_arguments())
        elif value >= 15:
            axis.text(center, 8.4, f"{value:.1f}%", ha="center", va="center", color="white", fontsize=11, **font_arguments())
        offset += value
    for fraction in (0.18, 0.82):
        x = subject_start + subject["value"] * fraction
        axis.plot([x, x], [7.5, 6.6], color=GRAY, linewidth=1.2, linestyle=(0, (4, 3)))


def draw_boxes(axis):
    """Draw four equal, dashed, number-free hypothesis boxes."""
    axis.text(0, 6.1, "仮説・未測定（数値での分解は不可能）", ha="left", va="center", color=TEXT_COLOR, fontsize=13, fontweight="bold", **font_arguments())
    gap = 2.0
    width = (100 - 3 * gap) / 4
    for index, (label, detail) in enumerate(HYPOTHESES):
        left = index * (width + gap)
        axis.add_patch(
            Rectangle((left, 1.6), width, 3.8, facecolor="#F8FAFC", edgecolor=GRAY, linewidth=1.4, linestyle=(0, (5, 3)))
        )
        center = left + width / 2
        axis.text(center, 4.6, label, ha="center", va="center", color=TEXT_COLOR, fontsize=12.5, fontweight="bold", **font_arguments())
        axis.text(center, 3.1, detail, ha="center", va="center", color=MUTED_COLOR, fontsize=10, linespacing=1.6, **font_arguments())


def plot_map(segments, sample_size, slide):
    """Draw and save the hypothesis map for the requested variant."""
    figure, axis = plt.subplots(figsize=(14, 8), facecolor="white")
    figure.subplots_adjust(top=0.84 if slide else 0.78, bottom=0.08, left=0.05, right=0.95)
    axis.set_xlim(0, 100)
    axis.set_ylim(0, 10)
    axis.set_xticks([])
    axis.set_yticks([])
    for spine in axis.spines.values():
        spine.set_visible(False)

    draw_bar(axis, segments)
    draw_boxes(axis)

    if not slide:
        unexplained_pct = segments[-1]["value"]
        figure.suptitle(f"未説明部分 {unexplained_pct:.1f}% の性質", x=0.05, y=0.95, ha="left", fontsize=20, fontweight="bold", color=TEXT_COLOR, **font_arguments())
        figure.text(0.05, 0.885, f"階層的重回帰（n = {sample_size:,}）で説明されない分散。以下は候補要因の仮説であり、数値での分解はできない。", ha="left", fontsize=11, color=MUTED_COLOR, **font_arguments())
    figure.text(0.95, 0.02, "注：枠内は候補要因の仮説であり、大きさや順序は寄与の大きさを意味しない。", ha="right", va="bottom", fontsize=9.5, color=MUTED_COLOR, **font_arguments())

    output_path = save_variant(figure, REPORT_OUTPUT_PATH, SLIDE_OUTPUT_PATH, slide)
    plt.close(figure)
    return output_path


def main():
    """Generate the requested chart variant and print its output path."""
    slide = "--slide" in sys.argv[1:]
    configure_font()
    segments, sample_size = load_segments(RESULTS_PATH)
    output_path = plot_map(segments, sample_size, slide)
    print(f"saved {output_path}")


if __name__ == "__main__":
    main()
