"""FastAPI app factory for the tech-content-web HTTP surface.

Mounts route modules and configures CORS for local dev frontends.
Resource clients (GCS, library index, future LLM) are constructed
lazily inside routes via Depends(), so cold-start cost is paid only when
a request needs them — consistent with the Cloud Run posture in
CLAUDE.md §9.

The app object at module scope is what `uvicorn api.main:app` imports.
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import chat, cron, health, library
from core.logging import setup_logging

log = logging.getLogger(__name__)


def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI(
        title="tech-content-web API",
        description="Library + chat endpoints backing the tech-content-web demo.",
        version="0.1.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "https://tech-content-frontend.vercel.app",
            "https://tech-content-frontend-dehga6lnuq-an.a.run.app",
            "https://tech-content-frontend-853267676956.asia-northeast1.run.app",
            "http://localhost:3000",
            "http://localhost:3107",
        ],
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(library.router)
    app.include_router(chat.router)
    app.include_router(cron.router)
    return app


app = create_app()
