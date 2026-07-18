"""Shared chart plumbing for the report figure scripts.

Holds the optional QIITA_CHART_FONT loading, the font-properties pass-through
for Japanese text, and the report/slide save-variant switch so the sibling
plot scripts cannot drift apart.
"""

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import font_manager

try:
    import japanize_matplotlib
    japanize_matplotlib.japanize()
except ImportError:
    pass

chart_font = None

SEGMENT_DEFS = [
    ("外的要因", "block1_r2", "#2563EB"),
    ("内容構造の追加寄与", "delta_r2", "#0F766E"),
    ("未説明部分", "unexplained", "#94A3B8"),
]


def load_segments(results_path):
    """Return the three decomposition segments and n, guarding the rounded total."""
    with results_path.open(encoding="utf-8") as handle:
        results = json.load(handle)
    hierarchical = results["hierarchical"]
    segments = [
        {"label": label, "value": hierarchical[key] * 100, "color": color}
        for label, key, color in SEGMENT_DEFS
    ]
    displayed_total = round(sum(round(segment["value"], 1) for segment in segments), 1)
    if displayed_total != 100.0:
        raise ValueError(f"Displayed percentages must total 100.0, got {displayed_total}")
    return segments, results["n"]


def configure_font():
    """Configure an optional read-only system font for Japanese chart labels."""
    global chart_font
    font_path = os.environ.get("QIITA_CHART_FONT")
    if not font_path:
        return
    resolved_path = Path(font_path)
    if not resolved_path.is_file():
        raise FileNotFoundError(f"Chart font not found: {resolved_path}")
    font_manager.fontManager.addfont(resolved_path)
    chart_font = font_manager.FontProperties(fname=resolved_path)


def font_arguments():
    """Return direct font properties when a chart font is configured."""
    if chart_font is None:
        return {}
    return {"fontproperties": chart_font}


def save_variant(figure, report_path, slide_path, slide):
    """Save the figure as the report PNG or the transparent slide PNG."""
    output_path = slide_path if slide else report_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if slide:
        figure.savefig(output_path, dpi=180, transparent=True)
    else:
        figure.savefig(output_path, dpi=180, facecolor=figure.get_facecolor())
    return output_path
