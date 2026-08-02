"""One-time GCS -> R2 corpus copy for spec 035 (Vercel migration) slice 2.

Reads every object under raw-blogs/ from the legacy GCS bucket via
Application Default Credentials, writes each byte-for-byte to the R2
bucket through the new core.gcs client, and prints a parity summary
(object count + total bytes on both sides). Additive and idempotent --
re-running overwrites identical keys with identical bytes.

Run inside the backend container while the gcloud ADC mount is still
present in docker-compose.yml and the S3_* vars are set in .env:

    docker compose run --rm backend python -m pipelines.copy_gcs_to_r2
"""

from google.cloud import storage

from core import gcs
from core.config import settings

PREFIX = "raw-blogs/"


def main() -> None:
    src_bucket = storage.Client(project=settings.GCP_PROJECT_ID).bucket(settings.GCS_BUCKET)
    blobs = list(src_bucket.list_blobs(prefix=PREFIX))
    src_bytes = sum(b.size or 0 for b in blobs)
    print(f"source gs://{settings.GCS_BUCKET}/{PREFIX}: {len(blobs)} objects, {src_bytes} bytes")

    client = gcs.get_client()
    copied = 0
    for blob in blobs:
        client.put_object(
            Bucket=settings.S3_BUCKET,
            Key=blob.name,
            Body=blob.download_as_bytes(),
            ContentType=blob.content_type or "application/json",
        )
        copied += 1
        if copied % 100 == 0:
            print(f"  copied {copied}/{len(blobs)}")

    dst_count = 0
    dst_bytes = 0
    paginator = client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=settings.S3_BUCKET, Prefix=PREFIX):
        for item in page.get("Contents", []):
            dst_count += 1
            dst_bytes += item["Size"]
    print(f"dest   r2 {settings.S3_BUCKET}/{PREFIX}: {dst_count} objects, {dst_bytes} bytes")

    if dst_count == len(blobs) and dst_bytes == src_bytes:
        print("PARITY OK")
    else:
        print("PARITY MISMATCH -- do not proceed; re-run or investigate before slice 2 sign-off")


if __name__ == "__main__":
    main()
