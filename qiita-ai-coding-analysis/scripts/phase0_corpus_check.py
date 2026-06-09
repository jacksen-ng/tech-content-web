"""Phase 0 corpus check for the Qiita AI-coding variance-decomposition study.

Confirms the current per-tag stock for the Tier-1 tag set and computes the
deduplicated union of articles created on or after 2025-01-01 (JST) across all
tags, so the sampling plan (census vs. random-1000) can be fixed before any
collection begins.

No article bodies are persisted in this phase. Only aggregate counts, a run
log, and a machine-readable summary are written, all under paths relative to
the bind-mounted project root (/app). The script is read-only against the
corpus and makes no sample selection based on the dependent variable.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

API_BASE = "https://qiita.com/api/v2"
JST = timezone(timedelta(hours=9))
CUTOFF = datetime(2025, 1, 1, 0, 0, 0, tzinfo=JST)
PER_PAGE = 100
MAX_PAGE = 100
USER_AGENT = "qiita-ai-coding-analysis/phase0 (local research)"

TAGS = [
    "ClaudeCode",
    "Cursor",
    "GitHubCopilot",
    "vibecoding",
    "Cline",
    "GeminiCLI",
    "Devin",
    "Windsurf",
    "AIコーディング",
]

PRECHECK_STOCK = {
    "ClaudeCode": 5616,
    "Cursor": 1307,
    "GitHubCopilot": 1116,
    "vibecoding": 465,
    "Cline": 231,
    "GeminiCLI": 352,
    "Devin": 111,
    "Windsurf": 60,
    "AIコーディング": 86,
}

DATA_DIR = "data"
RAW_DIR = "data/raw"
REPORTS_DIR = "reports"
LOG_PATH = "reports/phase0_corpus_check_log.txt"
SUMMARY_PATH = "reports/phase0_corpus_summary.json"


def resolve_token():
    """Return (token, env_var_name) preferring QIITA_TOKEN, else QIITA_API_KEY."""
    for name in ("QIITA_TOKEN", "QIITA_API_KEY"):
        value = os.environ.get(name)
        if value and value.strip():
            return value.strip(), name
    return None, None


def persistence_self_check():
    """Ensure the project data/reports dirs exist and data/ is writable."""
    for directory in (DATA_DIR, RAW_DIR, REPORTS_DIR):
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


def atomic_write(path, text):
    """Write text to path via a temp file then rename, avoiding partial files."""
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        handle.write(text)
    os.replace(tmp, path)


def api_get(path, params, token, max_retries=6):
    """GET a Qiita API path, returning (parsed_json, headers) with backoff."""
    url = f"{API_BASE}{path}"
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    delay = 2
    for attempt in range(max_retries):
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                body = response.read().decode("utf-8")
                response_headers = dict(response.headers.items())
                return json.loads(body), response_headers
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429) and attempt < max_retries - 1:
                retry_after = exc.headers.get("Retry-After")
                wait = int(retry_after) if retry_after and retry_after.isdigit() else delay
                time.sleep(wait)
                delay = min(delay * 2, 60)
                continue
            raise
        except urllib.error.URLError:
            if attempt < max_retries - 1:
                time.sleep(delay)
                delay = min(delay * 2, 60)
                continue
            raise
    raise RuntimeError(f"exhausted retries for {url}")


def parse_created(value):
    """Parse a Qiita ISO 8601 timestamp into a timezone-aware datetime."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def fetch_tag_stock(tag, token):
    """Return the all-time items_count for a tag, or None if unavailable."""
    encoded = urllib.parse.quote(tag, safe="")
    data, _ = api_get(f"/tags/{encoded}", None, token)
    return data.get("items_count")


def fetch_tag_ids_2025(tag, token):
    """Return (id_set, total_count_header) for a tag's items created >= cutoff.

    Pages /tags/:tag/items, which Qiita returns newest-first, and stops once a
    page falls entirely before the cutoff. Each item is re-filtered client side
    against the cutoff for exactness regardless of any server-side rounding.
    """
    encoded = urllib.parse.quote(tag, safe="")
    ids = set()
    total_header = None
    for page in range(1, MAX_PAGE + 1):
        data, response_headers = api_get(
            f"/tags/{encoded}/items",
            {"page": page, "per_page": PER_PAGE},
            token,
        )
        if total_header is None:
            total_header = response_headers.get("Total-Count")
        if not data:
            break
        page_had_recent = False
        for item in data:
            if parse_created(item["created_at"]) >= CUTOFF:
                ids.add(item["id"])
                page_had_recent = True
        if not page_had_recent:
            break
        if len(data) < PER_PAGE:
            break
        remaining = response_headers.get("Rate-Remaining")
        if remaining is not None and remaining.isdigit() and int(remaining) < 20:
            time.sleep(2)
    return ids, total_header


def build_summary(per_tag, union_ids, nominal_sum, started, finished, source):
    """Assemble the Phase 0 result dict including the sampling recommendation."""
    dedup_union = len(union_ids)
    overlap = nominal_sum - dedup_union
    overlap_rate = (overlap / nominal_sum) if nominal_sum else 0.0
    if dedup_union >= 1500:
        recommendation = "dedup_union >= 1500 -> random sample 1000 with a fixed seed"
    elif dedup_union >= 400:
        recommendation = "dedup_union in 400-1500 -> full census (no sampling)"
    else:
        recommendation = "dedup_union < 400 -> stop and discuss widening the tag set"
    return {
        "phase": 0,
        "token_source": source,
        "cutoff_jst": CUTOFF.isoformat(),
        "tags": TAGS,
        "per_tag": per_tag,
        "nominal_sum_2025_plus": nominal_sum,
        "dedup_union_2025_plus": dedup_union,
        "overlap_count": overlap,
        "overlap_rate": round(overlap_rate, 4),
        "recommendation": recommendation,
        "started_utc": started.isoformat(),
        "finished_utc": finished.isoformat(),
    }


def render_log(summary):
    """Render the human-readable run log text for the reports/ directory."""
    lines = []
    lines.append("Phase 0 corpus check — Qiita AI-coding variance-decomposition study")
    lines.append(f"token source : {summary['token_source']}")
    lines.append(f"cutoff (JST) : {summary['cutoff_jst']}")
    lines.append(f"started (UTC): {summary['started_utc']}")
    lines.append(f"finished(UTC): {summary['finished_utc']}")
    lines.append("")
    header = f"{'tag':16s} {'stock_now':>10s} {'precheck':>9s} {'2025+':>8s} {'total_hdr':>10s}"
    lines.append(header)
    lines.append("-" * len(header))
    for row in summary["per_tag"]:
        lines.append(
            f"{row['tag']:16s} {str(row['stock_all_time']):>10s} "
            f"{str(row['precheck_stock']):>9s} {str(row['count_2025_plus']):>8s} "
            f"{str(row['total_count_header']):>10s}"
        )
    lines.append("-" * len(header))
    lines.append(f"nominal_sum_2025_plus : {summary['nominal_sum_2025_plus']}")
    lines.append(f"dedup_union_2025_plus : {summary['dedup_union_2025_plus']}")
    lines.append(f"overlap_count         : {summary['overlap_count']}")
    lines.append(f"overlap_rate          : {summary['overlap_rate']}")
    lines.append(f"recommendation        : {summary['recommendation']}")
    lines.append("")
    return "\n".join(lines)


def report_persisted_files():
    """Print size and line count for files under data/ and reports/."""
    print("\nPersisted files (host can verify these on the bind mount):")
    for directory in (DATA_DIR, REPORTS_DIR):
        for root, _, files in os.walk(directory):
            for name in sorted(files):
                if name == ".gitkeep":
                    continue
                path = os.path.join(root, name)
                size = os.path.getsize(path)
                try:
                    with open(path, "r", encoding="utf-8") as handle:
                        line_count = sum(1 for _ in handle)
                except (UnicodeDecodeError, OSError):
                    line_count = "n/a"
                print(f"  {path:48s} {size:>8d} bytes  {line_count} lines")


def main():
    token, source = resolve_token()
    if not token:
        sys.stderr.write(
            "ERROR: no Qiita token found. Set QIITA_TOKEN (or QIITA_API_KEY) and "
            "pass it into the container, e.g.\n"
            "  docker run --rm -v \"$PWD\":/app -w /app --env-file .env "
            "python:3.12-slim python scripts/phase0_corpus_check.py\n"
            "Issue a token at https://qiita.com/settings/applications\n"
        )
        sys.exit(1)

    try:
        persistence_self_check()
    except Exception as exc:
        sys.stderr.write(
            f"ERROR: data/ is not writable ({exc}). Check the bind mount "
            "(-v \"$PWD\":/app -w /app); container-local paths are ephemeral.\n"
        )
        sys.exit(1)

    print(f"Token loaded from {source}. Querying {len(TAGS)} tags...\n")
    started = datetime.now(timezone.utc)
    per_tag = []
    union_ids = set()
    nominal_sum = 0

    for tag in TAGS:
        stock = fetch_tag_stock(tag, token)
        ids, total_header = fetch_tag_ids_2025(tag, token)
        count_2025 = len(ids)
        nominal_sum += count_2025
        union_ids.update(ids)
        per_tag.append(
            {
                "tag": tag,
                "stock_all_time": stock,
                "precheck_stock": PRECHECK_STOCK.get(tag),
                "count_2025_plus": count_2025,
                "total_count_header": total_header,
            }
        )
        print(f"  {tag:16s} stock_now={stock}  2025+={count_2025}")

    finished = datetime.now(timezone.utc)
    summary = build_summary(per_tag, union_ids, nominal_sum, started, finished, source)

    atomic_write(SUMMARY_PATH, json.dumps(summary, ensure_ascii=False, indent=2))
    atomic_write(LOG_PATH, render_log(summary))

    print("\n" + "=" * 60)
    print("Phase 0 summary")
    print("=" * 60)
    print(f"nominal_sum_2025_plus : {summary['nominal_sum_2025_plus']}")
    print(f"dedup_union_2025_plus : {summary['dedup_union_2025_plus']}")
    print(f"overlap_count         : {summary['overlap_count']}")
    print(f"overlap_rate          : {summary['overlap_rate']:.1%}")
    print(f"recommendation        : {summary['recommendation']}")
    report_persisted_files()


if __name__ == "__main__":
    main()
