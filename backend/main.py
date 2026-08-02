"""Vercel entrypoint exposing the FastAPI ASGI app at the project root.

Vercel's backend-framework detection routes every request path to this
app directly -- no rewrites -- so FastAPI receives original paths.
Local and Docker runs keep using `uvicorn api.main:app` and never
import this module.
"""

from api.main import app
