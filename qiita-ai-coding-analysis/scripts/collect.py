"""Phase 1 collection for the Qiita AI-coding variance-decomposition study.

Enumerates every article tagged with one of the nine Tier-1 tags and created on
or after 2025-01-01 (JST), deduplicates by item id, then draws a simple random
sample of 1,000 with a fixed, logged seed (no selection on the dependent
variable, time, or tags). The complete raw JSON for each sampled article is
written line by line to data/raw/articles.jsonl in append mode, with a
fetched_at timestamp and the author's follower count attached.

Reproducibility and crash-safety:
- The seed and the sampled id list are persisted to data/sample_frame.json on
  the first run and reused on every restart, so the sample never shifts.
- articles.jsonl is append-only; on restart, already-written ids are skipped.
- Author follower counts are cached in data/authors_cache.json.

All paths are relative to the bind-mounted project root (/app). No collection-
time field processing or filtering is done; the <100-character quality filter
belongs to Phase 2.
"""

import json
import os
import random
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
SAMPLE_SIZE = 1000
DEFAULT_SEED = 20250101
USER_AGENT = "qiita-ai-coding-analysis/phase1 (local research)"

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

DATA_DIR = "data"
RAW_DIR = "data/raw"
REPORTS_DIR = "reports"
RAW_JSONL = "data/raw/articles.jsonl"
FRAME_PATH = "data/sample_frame.json"
AUTHORS_CACHE_PATH = "data/authors_cache.json"
LOG_PATH = "reports/phase1_collect_log.txt"


def now_iso():
    """Return the current UTC time as an ISO 8601 string."""
    return datetime.now(timezone.utc).isoformat()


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


def enumerate_population(token):
    """Return {id: item} for all 2025+ articles across the Tier-1 tags.

    Pages /tags/:tag/items (newest-first), keeps the full item object on first
    sight of each id, and stops a tag once a page falls entirely before cutoff.
    """
    population = {}
    per_tag_counts = {}
    for tag in TAGS:
        encoded = urllib.parse.quote(tag, safe="")
        kept = 0
        for page in range(1, MAX_PAGE + 1):
            data, response_headers = api_get(
                f"/tags/{encoded}/items",
                {"page": page, "per_page": PER_PAGE},
                token,
            )
            if not data:
                break
            page_had_recent = False
            for item in data:
                if parse_created(item["created_at"]) >= CUTOFF:
                    page_had_recent = True
                    if item["id"] not in population:
                        population[item["id"]] = item
                    kept += 1
            if not page_had_recent or len(data) < PER_PAGE:
                break
            remaining = response_headers.get("Rate-Remaining")
            if remaining is not None and remaining.isdigit() and int(remaining) < 20:
                time.sleep(2)
        per_tag_counts[tag] = kept
        print(f"  enumerated {tag:16s} 2025+={kept}")
    return population, per_tag_counts


def load_jsonl_ids(path):
    """Return the set of item ids already present in a JSONL file."""
    ids = set()
    if not os.path.exists(path):
        return ids
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "id" in record:
                ids.add(record["id"])
    return ids


def load_json(path, default):
    """Load a JSON file, returning default if it does not exist."""
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def resolve_followers(item, cache, token):
    """Return (followers_count, source) preferring the embedded user object."""
    user = item.get("user") or {}
    embedded = user.get("followers_count")
    if embedded is not None:
        return embedded, "embedded"
    user_id = user.get("id")
    if user_id and user_id in cache:
        return cache[user_id], "cache"
    if user_id:
        data, _ = api_get(f"/users/{urllib.parse.quote(user_id, safe='')}", None, token)
        followers = data.get("followers_count")
        cache[user_id] = followers
        return followers, "api"
    return None, "unknown"


def build_or_load_frame(token, seed):
    """Return (sampled_ids, population, frame) loading from disk if present."""
    frame = load_json(FRAME_PATH, None)
    if frame is not None:
        print(f"Loaded existing sample frame: {len(frame['sampled_ids'])} ids, seed={frame['seed']}")
        return frame["sampled_ids"], None, frame
    print("No sample frame found; enumerating population...")
    population, per_tag_counts = enumerate_population(token)
    population_ids = sorted(population.keys())
    sample_n = min(SAMPLE_SIZE, len(population_ids))
    sampled_ids = sorted(random.Random(seed).sample(population_ids, sample_n))
    frame = {
        "seed": seed,
        "sample_size": sample_n,
        "population_size": len(population_ids),
        "per_tag_counts": per_tag_counts,
        "tags": TAGS,
        "cutoff_jst": CUTOFF.isoformat(),
        "enumerated_at_utc": now_iso(),
        "sampled_ids": sampled_ids,
    }
    atomic_write(FRAME_PATH, json.dumps(frame, ensure_ascii=False, indent=2))
    print(f"Sampled {sample_n} of {len(population_ids)} (seed={seed}); frame saved.")
    return sampled_ids, population, frame


def main():
    token, source = resolve_token()
    if not token:
        sys.stderr.write(
            "ERROR: no Qiita token found. Set QIITA_TOKEN (or QIITA_API_KEY) and "
            "pass it into the container via --env-file .env\n"
        )
        sys.exit(1)

    try:
        persistence_self_check()
    except Exception as exc:
        sys.stderr.write(
            f"ERROR: data/ is not writable ({exc}). Check the bind mount "
            "(-v \"$PWD\":/app -w /app).\n"
        )
        sys.exit(1)

    seed = int(os.environ.get("QIITA_SAMPLE_SEED", DEFAULT_SEED))
    print(f"Token loaded from {source}. Seed={seed}.\n")

    sampled_ids, population, frame = build_or_load_frame(token, seed)
    existing_ids = load_jsonl_ids(RAW_JSONL)
    authors_cache = load_json(AUTHORS_CACHE_PATH, {})

    counters = {
        "written": 0,
        "skipped_existing": 0,
        "missing": 0,
        "followers_embedded": 0,
        "followers_cache": 0,
        "followers_api": 0,
        "followers_unknown": 0,
    }

    started = now_iso()
    with open(RAW_JSONL, "a", encoding="utf-8") as out:
        for index, item_id in enumerate(sampled_ids, start=1):
            if item_id in existing_ids:
                counters["skipped_existing"] += 1
                continue
            item = population.get(item_id) if population else None
            if item is None:
                try:
                    item, _ = api_get(f"/items/{urllib.parse.quote(item_id, safe='')}", None, token)
                except urllib.error.HTTPError as exc:
                    if exc.code == 404:
                        counters["missing"] += 1
                        continue
                    raise
            followers, follower_source = resolve_followers(item, authors_cache, token)
            counters[f"followers_{follower_source}"] += 1
            record = dict(item)
            record["fetched_at"] = now_iso()
            record["_followers_count"] = followers
            record["_followers_source"] = follower_source
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            out.flush()
            counters["written"] += 1
            if counters["written"] % 100 == 0:
                atomic_write(AUTHORS_CACHE_PATH, json.dumps(authors_cache, ensure_ascii=False))
                print(f"  written {counters['written']} / {len(sampled_ids)}")

    atomic_write(AUTHORS_CACHE_PATH, json.dumps(authors_cache, ensure_ascii=False))
    finished = now_iso()

    total_lines = len(load_jsonl_ids(RAW_JSONL))
    log_lines = [
        "Phase 1 collection — Qiita AI-coding variance-decomposition study",
        f"token source     : {source}",
        f"seed             : {seed}",
        f"population_size  : {frame['population_size']}",
        f"sample_size      : {frame['sample_size']}",
        f"started (UTC)    : {started}",
        f"finished (UTC)   : {finished}",
        "",
        f"written this run : {counters['written']}",
        f"skipped existing : {counters['skipped_existing']}",
        f"missing (404)    : {counters['missing']}",
        f"jsonl total lines: {total_lines}",
        "",
        "followers source breakdown:",
        f"  embedded : {counters['followers_embedded']}",
        f"  cache    : {counters['followers_cache']}",
        f"  api      : {counters['followers_api']}",
        f"  unknown  : {counters['followers_unknown']}",
        "",
    ]
    atomic_write(LOG_PATH, "\n".join(log_lines))

    print("\n" + "=" * 60)
    print("Phase 1 summary")
    print("=" * 60)
    for line in log_lines:
        print(line)

    print("Persisted files (host can verify on the bind mount):")
    for path in (RAW_JSONL, FRAME_PATH, AUTHORS_CACHE_PATH, LOG_PATH):
        if os.path.exists(path):
            size = os.path.getsize(path)
            with open(path, "r", encoding="utf-8") as handle:
                count = sum(1 for _ in handle)
            print(f"  {path:36s} {size:>10d} bytes  {count} lines")


if __name__ == "__main__":
    main()
