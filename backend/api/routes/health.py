"""Liveness probe. No upstream calls so it stays cheap and reliable."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}
