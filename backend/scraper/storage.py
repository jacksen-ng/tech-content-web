"""Persist RawPost objects under raw-blogs/{source}/{yyyy-mm-dd}/{slug}.json.

The yyyy-mm-dd is the *JST* calendar date of `post.scraped_at`. The
cron fires at JST 08:00 (= UTC 23:00 the previous day), so a UTC-date
folder name would put every scheduled run into the "previous day"
folder relative to the user's local calendar. Aligning folder names to
JST matches the operator's mental model and is also the convention
used in the ai-news project. Same-day re-runs land in the same folder
and overwrite harmlessly because slug is deterministic per
(source, url).

Dedup is upstream of this module: sources call `object_store.list_slugs(source)`
before fetching, so save_post here only ever sees posts that should be
written. raw-blogs/ itself is the source of truth for "what we've
already scraped"; no separate dedup state file is maintained.
"""

import json
import logging
from dataclasses import asdict
from datetime import timedelta, timezone

from core import object_store
from scraper.sources.base import RawPost, default_slug_from_url

log = logging.getLogger(__name__)

JST = timezone(timedelta(hours=9))


def save_post(post: RawPost) -> str:
    """Write a RawPost as JSON to its canonical object key; return the key.

    Folder date is derived from `post.scraped_at` converted to JST.
    Overwrites the existing object at this key if one is already there.
    """

    date_str = post.scraped_at.astimezone(JST).strftime("%Y-%m-%d")
    slug = post.slug or default_slug_from_url(post.url)
    key = object_store.raw_blog_key(post.source, date_str, slug)
    existed = object_store.exists(key)
    payload = json.dumps(_to_dict(post), ensure_ascii=False)
    object_store.upload_json(key, payload)
    log.info(f"wrote ({'overwrote' if existed else 'new'}): {key}")
    return key


def _to_dict(post: RawPost) -> dict:
    d = asdict(post)
    if d.get("published_at") is not None:
        d["published_at"] = post.published_at.isoformat()
    d["scraped_at"] = post.scraped_at.isoformat()
    return d
