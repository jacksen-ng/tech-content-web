"""Cron-triggered crawl endpoint for the Vercel deployment.

Vercel Cron fires a GET with `Authorization: Bearer $CRON_SECRET`
(the header is attached automatically when that env var is set on
the project). Any request without the exact bearer is rejected 401,
so the public URL cannot trigger crawls. Replaces the Cloud Run Job
+ Cloud Scheduler pair (spec 035 slice 5).
"""

import hmac
import json
import logging
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Header, HTTPException

from core import object_store
from core.config import settings
from scraper.runner import run_all

HEARTBEAT_KEY = "cron-heartbeat.json"

log = logging.getLogger(__name__)

router = APIRouter()


@router.get("/cron/crawl")
def cron_crawl(authorization: str | None = Header(default=None)):
    expected = f"Bearer {settings.CRON_SECRET}"
    if not settings.CRON_SECRET or not hmac.compare_digest(authorization or "", expected):
        raise HTTPException(status_code=401, detail="unauthorized")
    started = time.monotonic()
    result = run_all()
    result["duration_seconds"] = round(time.monotonic() - started, 1)
    heartbeat = {"finished_at": datetime.now(timezone.utc).isoformat(), **result}
    object_store.upload_json(HEARTBEAT_KEY, json.dumps(heartbeat, ensure_ascii=False))
    log.info(f"cron crawl finished: {result}")
    return result
