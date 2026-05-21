"""Library endpoints — read-only views over the GCS raw-blogs corpus.

Three endpoints:
- GET /library/sources                       list the 3 publishers
- GET /library/sources/{publisher}/posts     list posts under a publisher
- GET /library/posts/{source}/{slug}         fetch a single post with body

The detail endpoint is keyed on (source, slug) rather than (publisher,
slug) because the underlying GCS layout is source-scoped and a slug is
only unique within its source folder. PostSummary carries the source
field so callers (the chat agent in PR 2) can always reconstruct this
URL from a list result.
"""

from fastapi import APIRouter, Depends, HTTPException, Query

from api.deps import library_index_dep
from api.schemas.library import (
    PostDetail,
    PostSummary,
    PostsResponse,
    PublisherSummary,
    PublishersResponse,
)
from library.index import LibraryIndex, PostRecord
from library.publishers import is_valid_publisher

router = APIRouter(prefix="/library", tags=["library"])


@router.get("/sources", response_model=PublishersResponse)
def get_sources(index: LibraryIndex = Depends(library_index_dep)) -> PublishersResponse:
    summaries = [
        PublisherSummary(
            key=s.key,
            display_name=s.display_name,
            post_count=s.post_count,
            latest_scraped_at=s.latest_scraped_at,
        )
        for s in index.publisher_summaries()
    ]
    return PublishersResponse(publishers=summaries)


@router.get("/sources/{publisher}/posts", response_model=PostsResponse)
def get_publisher_posts(
    publisher: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    index: LibraryIndex = Depends(library_index_dep),
) -> PostsResponse:
    if not is_valid_publisher(publisher):
        raise HTTPException(status_code=404, detail=f"unknown publisher: {publisher}")
    records, total = index.posts_for_publisher(publisher, limit=limit, offset=offset)
    return PostsResponse(
        publisher=publisher,
        total=total,
        posts=[_record_to_summary(r) for r in records],
    )


@router.get("/posts/{source}/{slug}", response_model=PostDetail)
def get_post_detail(
    source: str,
    slug: str,
    index: LibraryIndex = Depends(library_index_dep),
) -> PostDetail:
    record = index.post_detail(source, slug)
    if record is None:
        raise HTTPException(status_code=404, detail="post not found")
    return PostDetail(
        publisher=record.publisher,
        source=record.source,
        slug=record.slug,
        title=record.title,
        url=record.url,
        published_at=record.published_at,
        scraped_at=record.scraped_at,
        body_md=record.body_md,
    )


def _record_to_summary(r: PostRecord) -> PostSummary:
    return PostSummary(
        publisher=r.publisher,
        source=r.source,
        slug=r.slug,
        title=r.title,
        url=r.url,
        published_at=r.published_at,
        scraped_at=r.scraped_at,
    )
