"""GCS-backed library index with TTL refresh.

A single LibraryIndex singleton serves the /library endpoints. On the
first request after process boot it lists every blob under raw-blogs/
and downloads each one to extract metadata (title, url, dates, slug).
Body markdown is intentionally not held in memory; it is fetched on
demand via post_detail() when a caller wants the full text.

The cache is invalidated by elapsed time only — 5 minutes after the
last successful load, the next incoming request triggers a refresh
before serving. There is no background scheduler thread (consistent
with Cloud Run statelessness per CLAUDE.md §9: the next request after
TTL pays the latency, which on a parallel loader is ~1-2s for ~360
blobs).

Concurrency: a threading.Lock serialises refreshes so two simultaneous
expired requests do not both hit GCS. Reads outside the lock are safe
because a refresh fully rebuilds the in-memory structures before
swapping the snapshot pointers in.
"""

import json
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable

from core import gcs
from library.publishers import all_publishers, display_name_for, publisher_for

log = logging.getLogger(__name__)

TTL = timedelta(minutes=5)
LOAD_WORKERS = 16
RAW_BLOGS_PREFIX = "raw-blogs/"


@dataclass
class PostRecord:
    publisher: str
    source: str
    slug: str
    title: str
    url: str
    published_at: datetime | None
    scraped_at: datetime
    gcs_key: str


@dataclass
class PostDetailRecord:
    publisher: str
    source: str
    slug: str
    title: str
    url: str
    published_at: datetime | None
    scraped_at: datetime
    body_md: str


@dataclass
class PublisherSummaryRecord:
    key: str
    display_name: str
    post_count: int
    latest_scraped_at: datetime | None


class LibraryIndex:
    def __init__(self) -> None:
        self._by_publisher: dict[str, list[PostRecord]] = {}
        self._by_key: dict[tuple[str, str], PostRecord] = {}
        self._loaded_at: datetime | None = None
        self._lock = threading.Lock()

    def ensure_loaded(self) -> None:
        if not self._needs_refresh():
            return
        with self._lock:
            if not self._needs_refresh():
                return
            self._refresh()

    def _needs_refresh(self) -> bool:
        if self._loaded_at is None:
            return True
        return datetime.now(timezone.utc) - self._loaded_at >= TTL

    def _refresh(self) -> None:
        bucket = gcs.get_bucket()
        blobs = [b for b in bucket.list_blobs(prefix=RAW_BLOGS_PREFIX) if b.name.endswith(".json")]
        log.info(f"library index refresh: scanning {len(blobs)} blobs")
        records = list(_parallel_load(blobs))
        by_publisher: dict[str, list[PostRecord]] = {p: [] for p in all_publishers()}
        by_key: dict[tuple[str, str], PostRecord] = {}
        for rec in records:
            by_publisher.setdefault(rec.publisher, []).append(rec)
            by_key[(rec.source, rec.slug)] = rec
        for pub_records in by_publisher.values():
            pub_records.sort(key=lambda r: r.scraped_at, reverse=True)
        self._by_publisher = by_publisher
        self._by_key = by_key
        self._loaded_at = datetime.now(timezone.utc)
        log.info(
            f"library index loaded: {len(records)} posts across "
            f"{sum(1 for v in by_publisher.values() if v)} publishers"
        )

    def publisher_summaries(self) -> list[PublisherSummaryRecord]:
        self.ensure_loaded()
        out: list[PublisherSummaryRecord] = []
        for key in all_publishers():
            records = self._by_publisher.get(key, [])
            latest = max((r.scraped_at for r in records), default=None)
            out.append(
                PublisherSummaryRecord(
                    key=key,
                    display_name=display_name_for(key),
                    post_count=len(records),
                    latest_scraped_at=latest,
                )
            )
        return out

    def posts_for_publisher(self, key: str, limit: int, offset: int) -> tuple[list[PostRecord], int]:
        self.ensure_loaded()
        records = self._by_publisher.get(key, [])
        return records[offset:offset + limit], len(records)

    def post_detail(self, source: str, slug: str) -> PostDetailRecord | None:
        self.ensure_loaded()
        rec = self._by_key.get((source, slug))
        if rec is None:
            return None
        try:
            data = json.loads(gcs.get_bucket().blob(rec.gcs_key).download_as_text())
        except Exception as exc:
            log.warning(f"failed to load body for {rec.gcs_key}: {exc}")
            return None
        return PostDetailRecord(
            publisher=rec.publisher,
            source=rec.source,
            slug=rec.slug,
            title=rec.title,
            url=rec.url,
            published_at=rec.published_at,
            scraped_at=rec.scraped_at,
            body_md=data.get("body_md", ""),
        )


def _parallel_load(blobs: list) -> Iterable[PostRecord]:
    with ThreadPoolExecutor(max_workers=LOAD_WORKERS) as ex:
        for rec in ex.map(_load_one, blobs):
            if rec is not None:
                yield rec


def _load_one(blob) -> PostRecord | None:
    try:
        data = json.loads(blob.download_as_text())
    except Exception as exc:
        log.warning(f"skip blob {blob.name}: {exc}")
        return None
    source = data.get("source")
    if not source:
        return None
    publisher = publisher_for(source)
    if publisher is None:
        return None
    slug = data.get("slug") or _slug_from_key(blob.name)
    return PostRecord(
        publisher=publisher,
        source=source,
        slug=slug,
        title=data.get("title", ""),
        url=data.get("url", ""),
        published_at=_parse_iso(data.get("published_at")),
        scraped_at=_parse_iso(data.get("scraped_at")) or datetime.now(timezone.utc),
        gcs_key=blob.name,
    )


def _slug_from_key(key: str) -> str:
    return key.rsplit("/", 1)[-1].removesuffix(".json")


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


_singleton: LibraryIndex | None = None


def get_library_index() -> LibraryIndex:
    global _singleton
    if _singleton is None:
        _singleton = LibraryIndex()
    return _singleton
