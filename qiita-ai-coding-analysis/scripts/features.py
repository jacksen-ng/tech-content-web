"""Phase 2 feature extraction for the Qiita AI-coding variance-decomposition study.

Reads the raw sample (data/raw/articles.jsonl, read-only), applies the single
pre-registered quality filter (drop articles whose body Markdown is shorter than
100 characters), parses Block 1 (external) and Block 2 (content) features, and
writes data/features.csv via an atomic temp-file rename.

Feature definitions are kept aligned with the professor's feature set so the two
analyses stay comparable. Categorical levels are stored as stable English codes;
the JST hour-band mapping is documented in the run log. No randomness is used in
this phase.

All paths are relative to the bind-mounted project root (/app).
"""

import csv
import json
import math
import os
import re
import statistics
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
MIN_BODY_CHARS = 100

DATA_DIR = "data"
REPORTS_DIR = "reports"
RAW_JSONL = "data/raw/articles.jsonl"
FEATURES_CSV = "data/features.csv"
LOG_PATH = "reports/phase2_features_log.txt"

WEEKDAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

HEADING_RE = re.compile(r"^\s{0,3}#{1,6}(?:\s|$)")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")

NUMERIC_COLUMNS = [
    "likes_count",
    "followers_count",
    "followers_log",
    "article_age_days",
    "body_length",
    "code_block_count",
    "heading_count",
    "link_count",
    "image_count",
    "tag_count",
    "post_hour_jst",
]
CATEGORICAL_COLUMNS = ["post_hour_band", "post_weekday", "is_weekend"]

FIELDNAMES = [
    "id",
    "likes_count",
    "followers_count",
    "followers_log",
    "post_hour_jst",
    "post_hour_band",
    "post_weekday",
    "is_weekend",
    "article_age_days",
    "created_at",
    "fetched_at",
    "body_length",
    "code_block_count",
    "heading_count",
    "link_count",
    "image_count",
    "tag_count",
]


def persistence_self_check():
    """Ensure data/ and reports/ exist and data/ is writable."""
    for directory in (DATA_DIR, REPORTS_DIR):
        os.makedirs(directory, exist_ok=True)
    probe = os.path.join(DATA_DIR, ".write_test")
    try:
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write("ok")
        with open(probe, "r", encoding="utf-8") as handle:
            if handle.read() != "ok":
                raise IOError("write/readback mismatch")
    finally:
        if os.path.exists(probe):
            os.remove(probe)


def parse_dt(value):
    """Parse a Qiita/UTC ISO 8601 timestamp into a timezone-aware datetime."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def hour_band(hour):
    """Map a JST hour (0-23) to a four-level band code."""
    if 0 <= hour <= 5:
        return "late_night"
    if 6 <= hour <= 11:
        return "morning"
    if 12 <= hour <= 17:
        return "afternoon"
    return "evening"


def parse_markdown(body):
    """Return code-block, heading, link, and image counts from Markdown.

    A single pass tracks fenced-code state so that headings and links inside
    code samples are not counted. Links exclude images and in-page anchors.
    """
    in_fence = False
    code_blocks = 0
    headings = 0
    text_lines = []
    for line in body.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            if in_fence:
                in_fence = False
            else:
                in_fence = True
                code_blocks += 1
            continue
        if in_fence:
            continue
        if HEADING_RE.match(line):
            headings += 1
        text_lines.append(line)
    text = "\n".join(text_lines)
    images = len(IMAGE_RE.findall(text))
    links = sum(1 for url in LINK_RE.findall(text) if not url.strip().startswith("#"))
    return {
        "code_block_count": code_blocks,
        "heading_count": headings,
        "link_count": links,
        "image_count": images,
    }


def build_row(record):
    """Build a feature row from a raw article record, or None if filtered out."""
    body = record.get("body") or ""
    if len(body) < MIN_BODY_CHARS:
        return None
    created = parse_dt(record["created_at"])
    fetched = parse_dt(record["fetched_at"])
    created_jst = created.astimezone(JST)
    followers = record.get("_followers_count")
    followers_log = math.log(1 + followers) if followers is not None else ""
    age_days = (fetched - created).total_seconds() / 86400.0
    weekday_index = created_jst.weekday()
    markdown = parse_markdown(body)
    return {
        "id": record["id"],
        "likes_count": record.get("likes_count", 0),
        "followers_count": followers if followers is not None else "",
        "followers_log": round(followers_log, 6) if followers_log != "" else "",
        "post_hour_jst": created_jst.hour,
        "post_hour_band": hour_band(created_jst.hour),
        "post_weekday": WEEKDAY_NAMES[weekday_index],
        "is_weekend": 1 if weekday_index >= 5 else 0,
        "article_age_days": round(age_days, 4),
        "created_at": record["created_at"],
        "fetched_at": record["fetched_at"],
        "body_length": len(body),
        "code_block_count": markdown["code_block_count"],
        "heading_count": markdown["heading_count"],
        "link_count": markdown["link_count"],
        "image_count": markdown["image_count"],
        "tag_count": len(record.get("tags") or []),
    }


def atomic_write_csv(path, fieldnames, rows):
    """Write rows to a CSV via a temp file then rename, avoiding partial files."""
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    os.replace(tmp, path)


def summarize(rows):
    """Return distribution and missing-rate text for the feature columns."""
    total = len(rows)
    lines = []
    lines.append("Numeric columns (count, missing, min, median, mean, max):")
    for col in NUMERIC_COLUMNS:
        values = [r[col] for r in rows if r[col] != "" and r[col] is not None]
        missing = total - len(values)
        if values:
            lines.append(
                f"  {col:18s} n={len(values):4d} miss={missing:3d} "
                f"min={min(values):.3g} med={statistics.median(values):.3g} "
                f"mean={statistics.mean(values):.3g} max={max(values):.3g}"
            )
        else:
            lines.append(f"  {col:18s} n=0 miss={missing}")
    lines.append("")
    lines.append("Categorical columns (value counts):")
    for col in CATEGORICAL_COLUMNS:
        counts = {}
        for row in rows:
            counts[row[col]] = counts.get(row[col], 0) + 1
        ordered = sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))
        rendered = ", ".join(f"{key}={value}" for key, value in ordered)
        lines.append(f"  {col:18s} {rendered}")
    return "\n".join(lines)


def main():
    persistence_self_check()
    rows = []
    raw_count = 0
    dropped_short = 0
    with open(RAW_JSONL, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            raw_count += 1
            record = json.loads(line)
            row = build_row(record)
            if row is None:
                dropped_short += 1
                continue
            rows.append(row)

    atomic_write_csv(FEATURES_CSV, FIELDNAMES, rows)

    summary = summarize(rows)
    header = [
        "Phase 2 feature extraction — Qiita AI-coding variance-decomposition study",
        "",
        "JST hour-band mapping: late_night=0-5, morning=6-11, afternoon=12-17, evening=18-23",
        "Transforms: followers_log = ln(1 + followers_count); likes log applied in Phase 3",
        f"Quality filter: dropped body < {MIN_BODY_CHARS} chars",
        "",
        f"raw records      : {raw_count}",
        f"dropped (<100ch) : {dropped_short}",
        f"feature rows     : {len(rows)}",
        "",
    ]
    log_text = "\n".join(header) + summary + "\n"
    with open(LOG_PATH, "w", encoding="utf-8") as handle:
        handle.write(log_text)

    print("\n".join(header) + summary)
    print("\nPersisted files (host can verify on the bind mount):")
    for path in (FEATURES_CSV, LOG_PATH):
        if os.path.exists(path):
            size = os.path.getsize(path)
            with open(path, "r", encoding="utf-8") as handle:
                count = sum(1 for _ in handle)
            print(f"  {path:28s} {size:>9d} bytes  {count} lines")


if __name__ == "__main__":
    main()
