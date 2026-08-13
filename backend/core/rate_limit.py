"""Daily request caps backed by Upstash Redis.

Two counters share one code path, both keyed on the UTC calendar day and
expiring natively so there is no reaper:

    ratelimit:global:{day}        the spend fuse for the whole site
    ratelimit:user:{sub}:{day}    per-identity usage

The global fuse is what actually bounds the operator's LLM bill. The
per-user cap is enforced only when RATE_LIMIT_DAILY_PER_USER is greater
than zero, but its counter is written either way, so switching the cap on
later is an environment change rather than a code change (spec 038). A
limit of 0 means "disabled" for both, consistently.

Unlike chat.session_store, which degrades to per-request sessions when
Redis is unreachable, this module FAILS CLOSED. Losing session history is
cosmetic; losing the fuse would silently restore unlimited spend on the
operator's API keys, which is the failure this module exists to prevent.

Counters are incremented before the stream starts, so a request that
later crashes still counts against the day -- the error is biased toward
protecting the budget.
"""

import logging
from datetime import datetime, timezone

from fastapi import HTTPException
from upstash_redis import Redis

from core.config import settings

log = logging.getLogger(__name__)

GLOBAL_LIMIT_MESSAGE = "本日の利用上限に達しました。明日またお試しください。"
USER_LIMIT_MESSAGE = "本日の利用回数の上限に達しました。明日またお試しください。"
UNAVAILABLE_MESSAGE = "一時的に利用できません。しばらくしてからお試しください。"

TTL_SECONDS = 48 * 60 * 60
_GLOBAL_PREFIX = "ratelimit:global:"
_USER_PREFIX = "ratelimit:user:"

_redis: Redis | None = None


def _get_redis() -> Redis:
    global _redis
    if _redis is None:
        _redis = Redis(
            url=settings.UPSTASH_REDIS_REST_URL,
            token=settings.UPSTASH_REDIS_REST_TOKEN,
        )
    return _redis


def _utc_day() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _increment(key: str) -> int:
    """Bump a day counter, attaching the TTL on first write.

    A failed EXPIRE leaves a key without a TTL, which wastes a little
    memory but cannot lock anyone out: tomorrow's traffic lands on a
    different key.
    """
    redis = _get_redis()
    count = redis.incr(key)
    if count == 1:
        redis.expire(key, TTL_SECONDS)
    return count


def check_and_increment(user_id: str) -> None:
    """Count one chat request and refuse it if a cap is exceeded.

    Raises 429 when a cap trips and 503 when the counter store cannot be
    reached -- never returning quietly in the latter case, because an
    unreachable store means the fuse is not protecting anything.
    """
    day = _utc_day()
    try:
        global_count = _increment(_GLOBAL_PREFIX + day)
        user_count = _increment(f"{_USER_PREFIX}{user_id}:{day}")
    except Exception as exc:
        log.error(f"rate limit store unreachable; failing closed: {exc}")
        raise HTTPException(status_code=503, detail=UNAVAILABLE_MESSAGE) from exc

    global_limit = settings.RATE_LIMIT_DAILY_GLOBAL
    if global_limit > 0 and global_count > global_limit:
        log.error(f"global daily fuse tripped: {global_count} requests against limit {global_limit}")
        raise HTTPException(status_code=429, detail=GLOBAL_LIMIT_MESSAGE)

    user_limit = settings.RATE_LIMIT_DAILY_PER_USER
    if user_limit > 0 and user_count > user_limit:
        log.warning(f"per-user daily cap reached for {user_id}: {user_count} against limit {user_limit}")
        raise HTTPException(status_code=429, detail=USER_LIMIT_MESSAGE)
