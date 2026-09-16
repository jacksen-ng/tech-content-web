"""Bounded immutable ciphertext transport for the independent auth recovery journal."""

import hashlib
import hmac
import json
import re
from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from fastapi import APIRouter, HTTPException, Request, Response
from starlette.concurrency import run_in_threadpool

from core.config import settings

router = APIRouter(prefix="/internal/auth-journal", include_in_schema=False)
MAX_BYTES = 2_000_000
MAX_OBJECTS = 20_000
OBJECT_NAME = re.compile(r"[0-9]{12}-(intent|complete)\.json")
NO_STORE = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}


@lru_cache(maxsize=1)
def get_client():
    return boto3.client(
        "s3", endpoint_url=settings.S3_ENDPOINT_URL,
        aws_access_key_id=settings.S3_ACCESS_KEY_ID,
        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        region_name="auto",
        config=Config(connect_timeout=2, read_timeout=3, retries={"total_max_attempts": 1}),
    )


def authorize(request: Request) -> str:
    secret = settings.AUTH_JOURNAL_TRANSPORT_SECRET
    origin = settings.AUTH_JWT_ISSUER
    environment = settings.AUTH_JOURNAL_ENVIRONMENT
    if len(secret) < 32 or not origin or environment not in {"production", "preview", "test"}:
        raise HTTPException(503, "Recovery journal unavailable", headers=NO_STORE)
    actual = request.headers.get("authorization", "").encode()
    if not hmac.compare_digest(actual, f"Bearer {secret}".encode()):
        raise HTTPException(401, "Unauthorized", headers=NO_STORE)
    digest = hashlib.sha256(origin.encode()).hexdigest()
    return f"auth-recovery/v1/{environment}/{digest}/"


def read_object(key: str) -> bytes:
    obj = get_client().get_object(Bucket=settings.S3_BUCKET, Key=key)
    body = obj["Body"]
    try:
        if obj.get("ContentLength", MAX_BYTES + 1) > MAX_BYTES:
            raise ValueError("Oversized journal object")
        value = body.read(MAX_BYTES + 1)
        if len(value) > MAX_BYTES:
            raise ValueError("Oversized journal object")
        return value
    finally:
        body.close()


def immutable_put(key: str, value: bytes) -> None:
    try:
        get_client().put_object(
            Bucket=settings.S3_BUCKET,
            Key=key,
            Body=value,
            ContentType="application/octet-stream",
            CacheControl="no-store",
            IfNoneMatch="*",
        )
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") not in {"PreconditionFailed", "412"}:
            raise
    if read_object(key) != value:
        raise HTTPException(409, "Journal object conflict", headers=NO_STORE)


def list_objects(prefix: str) -> list[str]:
    result = []
    paginator = get_client().get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=settings.S3_BUCKET, Prefix=prefix):
        for item in page.get("Contents", []):
            name = item["Key"].removeprefix(prefix)
            if not OBJECT_NAME.fullmatch(name) or len(result) >= MAX_OBJECTS:
                raise ValueError("Invalid or oversized journal")
            result.append(name)
    return sorted(result)


@router.get("")
async def list_journal(request: Request, head: bool = False):
    prefix = authorize(request)
    try:
        if head:
            page = await run_in_threadpool(get_client().list_objects_v2, Bucket=settings.S3_BUCKET, Prefix=prefix, MaxKeys=2)
            keys = [item["Key"].removeprefix(prefix) for item in page.get("Contents", [])]
            if any(not OBJECT_NAME.fullmatch(name) for name in keys):
                raise ValueError("Invalid journal head")
        else:
            keys = await run_in_threadpool(list_objects, prefix)
        return Response(json.dumps({"keys": keys}), media_type="application/json", headers=NO_STORE)
    except Exception:
        raise HTTPException(503, "Recovery journal unavailable", headers=NO_STORE) from None


@router.api_route("/{name}", methods=["GET", "POST"])
async def journal_object(name: str, request: Request):
    prefix = authorize(request)
    if not OBJECT_NAME.fullmatch(name):
        raise HTTPException(400, "Invalid journal object", headers=NO_STORE)
    try:
        if request.method == "GET":
            value = await run_in_threadpool(read_object, f"{prefix}{name}")
            return Response(value, media_type="application/octet-stream", headers=NO_STORE)
        if request.headers.get("content-type") != "application/octet-stream":
            raise HTTPException(400, "Invalid journal content", headers=NO_STORE)
        value = bytearray()
        async for chunk in request.stream():
            if len(value) + len(chunk) > MAX_BYTES:
                raise HTTPException(413, "Journal object too large", headers=NO_STORE)
            value.extend(chunk)
        if not value:
            raise HTTPException(400, "Empty journal object", headers=NO_STORE)
        await run_in_threadpool(immutable_put, f"{prefix}{name}", bytes(value))
        return Response(status_code=204, headers=NO_STORE)
    except HTTPException:
        raise
    except ClientError as exc:
        if request.method == "GET" and exc.response.get("Error", {}).get("Code") in {"NoSuchKey", "404", "NotFound"}:
            raise HTTPException(404, "Journal object not found", headers=NO_STORE) from None
        raise HTTPException(503, "Recovery journal unavailable", headers=NO_STORE) from None
    except Exception:
        raise HTTPException(503, "Recovery journal unavailable", headers=NO_STORE) from None
