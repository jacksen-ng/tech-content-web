"""Object storage client + helpers for object key conventions.

Backed by any S3-compatible store -- Cloudflare R2 in production --
through boto3. Credentials are explicit S3_* environment variables;
no ambient cloud identity (ADC) is assumed anywhere.
"""

from functools import lru_cache

import boto3
from botocore.exceptions import ClientError

from core.config import settings

_MISSING_CODES = {"404", "NoSuchKey", "NotFound"}


@lru_cache(maxsize=1)
def get_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL,
        aws_access_key_id=settings.S3_ACCESS_KEY_ID,
        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        region_name="auto",
    )


def raw_blog_key(source: str, date_str: str, slug: str) -> str:
    """Return the canonical key for a scraped blog post.

    Layout: raw-blogs/{source}/{yyyy-mm-dd}/{slug}.json
    """

    return f"raw-blogs/{source}/{date_str}/{slug}.json"


def exists(key: str) -> bool:
    try:
        get_client().head_object(Bucket=settings.S3_BUCKET, Key=key)
        return True
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") in _MISSING_CODES:
            return False
        raise


def upload_json(key: str, payload: str) -> None:
    get_client().put_object(
        Bucket=settings.S3_BUCKET,
        Key=key,
        Body=payload.encode("utf-8"),
        ContentType="application/json",
    )


def download_text(key: str) -> str:
    """Return the object body decoded as UTF-8."""

    obj = get_client().get_object(Bucket=settings.S3_BUCKET, Key=key)
    return obj["Body"].read().decode("utf-8")


def list_keys(prefix: str) -> list[str]:
    """Every object key under prefix, across all result pages."""

    paginator = get_client().get_paginator("list_objects_v2")
    keys: list[str] = []
    for page in paginator.paginate(Bucket=settings.S3_BUCKET, Prefix=prefix):
        for item in page.get("Contents", []):
            keys.append(item["Key"])
    return keys


def list_slugs(source: str) -> set[str]:
    """Slugs persisted under raw-blogs/{source}/ across all date subfolders.

    Source classes call this before fetching to skip URLs already stored.
    Slug computation is deterministic per (source, upstream URL), so a slug
    present in this set means the same upstream URL has already been
    scraped on some previous run and does not need to be fetched again.
    """

    prefix = f"raw-blogs/{source}/"
    slugs: set[str] = set()
    for key in list_keys(prefix):
        if not key.endswith(".json"):
            continue
        slugs.add(key.rsplit("/", 1)[-1].removesuffix(".json"))
    return slugs
