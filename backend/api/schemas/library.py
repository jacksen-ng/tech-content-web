"""Pydantic schemas for the /library HTTP API.

These models define the wire shape consumed by the frontend Library
page. PostSummary is what list endpoints return (no body); PostDetail
extends it with body_md and is served only by /library/posts/...
"""

from datetime import datetime

from pydantic import BaseModel


class PublisherSummary(BaseModel):
    key: str
    display_name: str
    post_count: int
    latest_scraped_at: datetime | None


class PostSummary(BaseModel):
    publisher: str
    source: str
    slug: str
    title: str
    url: str
    published_at: datetime | None
    scraped_at: datetime


class PostDetail(PostSummary):
    body_md: str


class PublishersResponse(BaseModel):
    publishers: list[PublisherSummary]


class PostsResponse(BaseModel):
    publisher: str
    total: int
    posts: list[PostSummary]
