"""Runtime loader for per-publisher style sidecars.

Reads `reports/<jst-date>/style_profiles/<publisher>.json` and hydrates
a `StyleProfile`. The latest dated subdirectory is auto-selected at
load time, mirroring how `AnalysisAgent._latest_features_path` discovers
the most recent `features.json`.

Returns `None` when the sidecar is absent — callers must fall back to
`AnalysisAgent.get_publisher_stats` to keep the demo running on
deployments where the sidecar generator has not been re-run yet.
"""

import json
import logging
import os
from pathlib import Path

from agents.contracts import StyleProfile
from library.publishers import is_valid_publisher

log = logging.getLogger(__name__)

REPORTS_DIR = Path(os.environ.get("REPORTS_DIR", "/reports"))


class StyleAgent:
    def __init__(self, reports_dir: Path = REPORTS_DIR) -> None:
        self._reports_dir = reports_dir
        self._cache: dict[str, StyleProfile] = {}
        self._latest_dir_resolved = False
        self._latest_dir: Path | None = None

    def load(self, publisher: str) -> StyleProfile | None:
        if not is_valid_publisher(publisher):
            return None
        if publisher in self._cache:
            return self._cache[publisher]

        path = self._sidecar_path(publisher)
        if path is None or not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            log.warning(f"failed to load style sidecar {path}: {exc}")
            return None

        profile = _hydrate(data)
        self._cache[publisher] = profile
        return profile

    def _sidecar_path(self, publisher: str) -> Path | None:
        if not self._latest_dir_resolved:
            self._latest_dir = _latest_style_profiles_dir(self._reports_dir)
            self._latest_dir_resolved = True
        if self._latest_dir is None:
            return None
        return self._latest_dir / f"{publisher}.json"


def _latest_style_profiles_dir(reports_dir: Path) -> Path | None:
    if not reports_dir.exists():
        return None
    candidates = sorted(
        (p for p in reports_dir.iterdir() if p.is_dir() and (p / "style_profiles").is_dir()),
        reverse=True,
    )
    if not candidates:
        return None
    return candidates[0] / "style_profiles"


def _hydrate(data: dict) -> StyleProfile:
    top_h2_phrases = [tuple(item) for item in data.get("top_h2_phrases", [])]
    section_sequences = [
        (list(item[0]), int(item[1])) for item in data.get("section_sequences", [])
    ]
    return StyleProfile(
        publisher=data["publisher"],
        publisher_display=data.get("publisher_display", data["publisher"]),
        post_count=int(data.get("post_count", 0)),
        avg_title_chars=int(data.get("avg_title_chars", 0)),
        avg_h2_count=float(data.get("avg_h2_count", 0.0)),
        avg_code_blocks=float(data.get("avg_code_blocks", 0.0)),
        avg_body_chars=int(data.get("avg_body_chars", 0)),
        title_pattern_counts=dict(data.get("title_pattern_counts", {})),
        top_h2_phrases=top_h2_phrases,
        section_sequences=section_sequences,
        content_type_counts=dict(data.get("content_type_counts", {})),
        sample_titles=list(data.get("sample_titles", [])),
        sample_opening_paragraphs=list(data.get("sample_opening_paragraphs", [])),
        representative_outlines=[list(o) for o in data.get("representative_outlines", [])],
        generated_at=data.get("generated_at", ""),
    )


_singleton: StyleAgent | None = None


def get_style_agent() -> StyleAgent:
    global _singleton
    if _singleton is None:
        _singleton = StyleAgent()
    return _singleton
