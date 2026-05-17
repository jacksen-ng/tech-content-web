"""Persist RawPost objects to GCS under raw-blogs/{source}/{date}/{slug}.json.

Every scrape run overwrites whatever was at the same key. GCS's
upload_from_string is atomic, so this is the equivalent of "delete then
create" without the race window. No separate dedup state is kept.
"""

import json
import logging
import re
from dataclasses import asdict
from urllib.parse import urlparse

from core import gcs
from scraper.sources.base import RawPost

log = logging.getLogger(__name__)


def save_post(post: RawPost) -> str:
    """Write a RawPost as JSON to its canonical GCS key; return the key.

    Overwrites the existing object at this key if one is already there.
    """

    date_str = (post.published_at or post.scraped_at).strftime("%Y-%m-%d")
    slug = _slug_from_url(post.url)
    key = gcs.raw_blog_key(post.source, date_str, slug)
    existed = gcs.exists(key)
    payload = json.dumps(_to_dict(post), ensure_ascii=False)
    gcs.upload_json(key, payload)
    log.info(f"wrote ({'overwrote' if existed else 'new'}): {key}")
    return key


def _to_dict(post: RawPost) -> dict:
    d = asdict(post)
    if d.get("published_at") is not None:
        d["published_at"] = post.published_at.isoformat()
    d["scraped_at"] = post.scraped_at.isoformat()
    return d


def _slug_from_url(url: str) -> str:
    path = urlparse(url).path.rstrip("/")
    slug = path.rsplit("/", 1)[-1] or "index"
    slug = re.sub(r"[^a-zA-Z0-9._-]", "-", slug)
    return slug[:120]
