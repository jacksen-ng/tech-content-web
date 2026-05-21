"""Read-only data service over reports/<latest>/features.json.

Loads BlogFeatures sidecar emitted by the analyzer pipeline and exposes
per-publisher aggregates that the content/main agents weave into their
system prompts. Every number returned here comes from a real
BlogFeatures field — no value is invented, per CLAUDE.md §12.4.

The features.json lives at REPORTS_DIR/<jst-date>/features.json. Inside
the docker-compose backend container the host's ./reports is bind-mounted
to /reports (see docker-compose.yml). The latest dated subdirectory is
auto-selected at load time.

This service does not call the LLM. It is one of the "three agents" in
v1 only in the user-facing sense — it is functionally a deterministic
data provider.
"""

import json
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

from library.publishers import is_valid_publisher, publisher_for

log = logging.getLogger(__name__)

REPORTS_DIR = Path(os.environ.get("REPORTS_DIR", "/reports"))


@dataclass
class PublisherStats:
    publisher: str
    post_count: int
    avg_title_chars: int
    avg_h2_count: float
    avg_code_blocks: float
    avg_body_chars: int
    representative_outlines: list[list[str]] = field(default_factory=list)


class AnalysisAgent:
    def __init__(self) -> None:
        self._features_by_publisher: dict[str, list[dict]] = {}
        self._loaded: bool = False

    def ensure_loaded(self) -> None:
        if self._loaded:
            return
        path = _latest_features_path()
        if path is None:
            log.warning(f"no features.json under {REPORTS_DIR}; analysis disabled")
            self._loaded = True
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            log.warning(f"failed to load {path}: {exc}")
            self._loaded = True
            return

        bucket: dict[str, list[dict]] = {}
        for feat in data:
            source = feat.get("source")
            pub = publisher_for(source) if source else None
            if pub is None:
                continue
            bucket.setdefault(pub, []).append(feat)
        self._features_by_publisher = bucket
        self._loaded = True
        log.info(
            f"analysis loaded {path}: "
            + ", ".join(f"{p}={len(v)}" for p, v in bucket.items())
        )

    def get_publisher_stats(self, publisher: str) -> PublisherStats | None:
        self.ensure_loaded()
        if not is_valid_publisher(publisher):
            return None
        rows = self._features_by_publisher.get(publisher, [])
        if not rows:
            return PublisherStats(
                publisher=publisher,
                post_count=0,
                avg_title_chars=0,
                avg_h2_count=0.0,
                avg_code_blocks=0.0,
                avg_body_chars=0,
                representative_outlines=[],
            )
        return PublisherStats(
            publisher=publisher,
            post_count=len(rows),
            avg_title_chars=int(_mean(rows, "title_char_count")),
            avg_h2_count=round(_mean(rows, "h2_count"), 1),
            avg_code_blocks=round(_mean(rows, "code_block_count"), 1),
            avg_body_chars=int(_mean(rows, "body_char_count")),
            representative_outlines=_representative_outlines(rows, k=3),
        )


def _latest_features_path() -> Path | None:
    if not REPORTS_DIR.exists():
        return None
    candidates = sorted(
        (p for p in REPORTS_DIR.iterdir() if p.is_dir() and (p / "features.json").exists()),
        reverse=True,
    )
    if not candidates:
        return None
    return candidates[0] / "features.json"


def _mean(rows: list[dict], key: str) -> float:
    values = [r.get(key, 0) or 0 for r in rows]
    if not values:
        return 0.0
    return sum(values) / len(values)


def _representative_outlines(rows: list[dict], k: int) -> list[list[str]]:
    scored = [
        (r, len(r.get("h2_texts", [])), r.get("body_word_count", 0))
        for r in rows
        if r.get("h2_texts")
    ]
    scored.sort(key=lambda x: (x[1], x[2]), reverse=True)
    out: list[list[str]] = []
    for r, _h2, _words in scored[: k * 3]:
        cleaned = [_strip_markdown_emphasis(h) for h in r.get("h2_texts", [])[:6]]
        cleaned = [c for c in cleaned if c]
        if cleaned and len(out) < k:
            out.append(cleaned)
    return out


def _strip_markdown_emphasis(text: str) -> str:
    return text.strip().strip("*").strip("_").strip()


_singleton: AnalysisAgent | None = None


def get_analysis_agent() -> AnalysisAgent:
    global _singleton
    if _singleton is None:
        _singleton = AnalysisAgent()
    return _singleton
