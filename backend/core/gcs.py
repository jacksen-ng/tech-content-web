"""Cloud Storage client + helpers for object key conventions.

Authentication uses Application Default Credentials: on Cloud Run the
container's service account; locally, whatever gcloud auth picks up.
"""

from functools import lru_cache

from google.cloud import storage

from core.config import settings


@lru_cache(maxsize=1)
def get_client() -> storage.Client:
    return storage.Client(project=settings.GCP_PROJECT_ID)


@lru_cache(maxsize=1)
def get_bucket() -> storage.Bucket:
    return get_client().bucket(settings.GCS_BUCKET)


def raw_blog_key(source: str, date_str: str, slug: str) -> str:
    """Return the canonical key for a scraped blog post.

    Layout: raw-blogs/{source}/{yyyy-mm-dd}/{slug}.json
    """

    return f"raw-blogs/{source}/{date_str}/{slug}.json"


def exists(key: str) -> bool:
    return get_bucket().blob(key).exists()


def upload_json(key: str, payload: str) -> None:
    blob = get_bucket().blob(key)
    blob.upload_from_string(payload, content_type="application/json")


def list_slugs(source: str) -> set[str]:
    """Slugs persisted under raw-blogs/{source}/ across all date subfolders.

    Source classes call this before fetching to skip URLs already in GCS.
    Slug computation is deterministic per (source, upstream URL), so a slug
    present in this set means the same upstream URL has already been
    scraped on some previous run and does not need to be fetched again.
    """

    prefix = f"raw-blogs/{source}/"
    slugs: set[str] = set()
    for blob in get_bucket().list_blobs(prefix=prefix):
        if not blob.name.endswith(".json"):
            continue
        slugs.add(blob.name.rsplit("/", 1)[-1].removesuffix(".json"))
    return slugs
