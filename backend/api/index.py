"""Vercel Python entrypoint exposing the FastAPI ASGI app.

Vercel routes every request here via the rewrite in vercel.json;
FastAPI then dispatches on the original request path. Local and
Docker runs keep using `uvicorn api.main:app` and never import
this module.
"""

from api.main import app
