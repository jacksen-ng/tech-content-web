# backend/

This repo's Python backend. It serves **two deploy targets from one image**: the FastAPI app (Cloud Run Service `tech-content-backend`) and the daily crawler (Cloud Run Job `crawler`). Keep the `Dockerfile` default CMD as the crawler entry; override per-target.

## Subdirectory map

| Dir | What it is |
|---|---|
| `api/` | FastAPI HTTP surface — routes (`routes/`) + wire schemas (`schemas/`) + `deps.py` lazy DI + `main.py` (app + CORS) |
| `agents/` | The 5-agent loop (Main / Content / Analysis / Knowledge / Style) + the `providers/` LLM abstraction (Gemini / OpenAI / auto-fallback) |
| `analyzer/` | Offline deterministic feature extraction → `BlogFeatures`; style sidecars; prose narrator |
| `chat/` | Upstash-Redis session store (JSON per session, sliding 30-min TTL; spec 035) |
| `core/` | Cross-cutting: `config.py`, `gcs.py`, `logging.py` |
| `library/` | Post index + keyword-overlap search over the corpus |
| `pipelines/` | Crawl orchestration entrypoints (e.g. `crawl_all`) |
| `scraper/` | Daily crawl of the 5 locked sources (`sources/` + base mechanisms) |
| `search/` | Serper web-search client |

## Conventions
snake_case, f-strings only, 4-space indent, **no inline comments** (docstrings encouraged). User-facing system prompts stay Japanese; code/docstrings English.

## Full picture (skills)
`tcw-backend` (api / agents / chat) · `tcw-data-knowledge` (analyzer / scraper / library) · `tcw-cloud-infra` (deploy, secrets, the shared image).
