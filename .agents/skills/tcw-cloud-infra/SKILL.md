---
name: tcw-cloud-infra
description: Cloud and deployment domain context for tech-content-web. Load when working on the Vercel projects, deploys and preview builds, Vercel Cron, CORS, Cloudflare R2 object storage, Upstash Redis sessions, environment variables, or anything in backend/vercel.json, docker-compose.yml or scripts/. Covers the Vercel layout, the zero-config FastAPI routing gotcha, cron auth, secrets discipline, and serverless constraints.
---

# tcw-cloud-infra

> **Snapshot — verify before trusting.** Resource names, flags, and file paths below are point-in-time, and cloud state can change outside the repo. Per harness-engineering Phase 3.5, Read the live config (and, when it matters, confirm with `vercel env ls` / a live probe) before acting; if it has drifted, the live config wins — update this skill.
> **Ground-truth anchors:** `backend/vercel.json` · `backend/main.py` (zero-config entry) · CORS allow-list `backend/api/main.py` · `backend/core/object_store.py` · `backend/chat/session_store.py` · `docker-compose.yml` · `scripts/analyze.sh` · spec `docs/specs/035-vercel-migration/`.

## Platform
**Vercel** (org `jacksens-projects`), two projects deployed from this one repo. Live inspection on 2026-09-16 found the latest frontend deployment's functions in **`iad1`**, while the backend's FastAPI function is in **`hnd1` (Tokyo)**. Do not assume a shared region when selecting the authentication database. The frontend project currently selects **Node.js 24.x**; spec 042 has additional Node 24 container verification, alongside its initial Node 22 proof.

| Project | Root | What it is |
|---|---|---|
| `tech-content-backend` | `backend/` | FastAPI, zero-config Python detection |
| `tech-content-frontend` | `frontend/` | Next.js |

Storage and state live outside Vercel:

| Concern | Service | Accessed via |
|---|---|---|
| Raw corpus + heartbeat | **Cloudflare R2**, bucket `tech-content-web-raw` | `backend/core/object_store.py` — boto3 against the S3 API, explicit `S3_*` credentials, **no ambient cloud identity** |
| Chat sessions | **Upstash Redis** (REST) | `backend/chat/session_store.py` — JSON per session, sliding 30-min TTL, native `EXPIRE`, no reaper |

**Auth database (specs 042/043).** Neon PostgreSQL holds Better Auth identity/session state and Resend sends mail. Code is opt-in through `AUTH_MODE=better-auth`, which is set on both production projects since 2026-09-23 (spec 043); removing it selects the retained Supabase path as rollback. Corpus and chat persistence stay on R2/Redis. See tcw-db and `docs/specs/042-better-auth-migration/operations.md` for runtime-only secrets, matched frontend/backend settings and pending recovery/release gates. Do not mistake the preparation legacy mode for a rehearsed rollback.

GCP is gone entirely — all four projects were deleted 2026-08-10/11 and the billing account has zero linked projects. Nothing in this repo may reintroduce a GCP dependency without a new spec (spec 035 migrated off it; spec 036 removed the residue).

## Deploys
**Vercel's Git integration is the CI/CD.** There is no `.github/workflows/` — the directory is empty (0 files). A push builds and deploys; there is no workflow file to keep in sync, which retires the whole per-target `paths:` filter split and its filter-width asymmetry gotcha.

### Routing gotcha that cost a real deploy (L-015)
The backend is detected **zero-config**: `backend/main.py` at the project root re-exports the FastAPI app. Do **not** add `rewrites` to `backend/vercel.json` — Vercel changed rewrite semantics for backend-framework projects, and a rewrite delivers the *destination* path to the app instead of the original request path, 404-ing every route (including FastAPI's own `/docs`) while the CORS middleware still answers. That change was announced only as a WARNING inside the build log. **Read the first deploy's full build log before debugging anything else.**

`backend/vercel.json` carries only `regions` and `crons`. Keep it that way.

## Cron
`backend/vercel.json` declares one job: `/cron/crawl` at `0 23 * * *` UTC (= JST 08:00), replacing the old Cloud Run Job + Cloud Scheduler pair.

Vercel attaches `Authorization: Bearer $CRON_SECRET` automatically when that env var is set on the project. `backend/api/routes/cron.py` rejects anything else with 401 via `hmac.compare_digest`, so the public URL cannot trigger a crawl.

**Heartbeat.** Each run writes `cron-heartbeat.json` to R2 with `finished_at`, `fetched`, `saved`, `failures`, `duration_seconds`. This is the only observability the crawl has — there is no alerting. Reading it is how you learn the crawl is healthy:

```bash
curl -s --aws-sigv4 "aws:amz:auto:s3" --user "$S3_ACCESS_KEY_ID:$S3_SECRET_ACCESS_KEY" \
  "$S3_ENDPOINT_URL/$S3_BUCKET/cron-heartbeat.json"
```

**Read `fetched` against `saved`, not just `failures`.** `scraper/runner.py` records fetch failures in `failures` but only *logs* save failures, so a broken write path yields `fetched: N, saved: 0, failures: []` — one digit from a healthy no-new-posts run, while the endpoint still returns 200. A source that silently returns zero posts (upstream moved, selector stale) also leaves `failures` empty.

## CORS
`backend/api/main.py` keeps an explicit `allow_origins` list — **never `["*"]`**. It must contain the live frontend origin plus the localhost ports used by `docker compose up`. A missing origin is a browser-only failure: the server looks healthy and only the browser console shows it.

## Serverless constraints to respect
- **Stateless** — no local disk between invocations; durable state goes to R2 or Upstash.
- **Cold starts** — heavy top-level imports hurt p99; lazy-init LLM clients and any pools. `object_store.get_client()` is `lru_cache`d for this reason.
- **Streaming** — the chat route is SSE; stream early rather than buffering a whole response.
- **The Dockerfile is local-only now.** `backend/Dockerfile`'s `CMD ["python", "-m", "pipelines.crawl_all"]` is no longer a deploy target — Vercel does not build it. It serves `docker compose up` and `scripts/analyze.sh`. Changing it cannot affect production.

## Secrets discipline
Credentials are Vercel project environment variables, injected at container start. On `tech-content-backend` (Production): `CRON_SECRET`, `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`, `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `SERPER_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`.

Inspect names (never values) with `vercel env ls production` from `backend/`. `.env` at the repo root is local-dev only and gitignored; `scripts/analyze.sh` and `docker-compose.yml` read `S3_*` from it. **Never log a full key — mask all but the last 4 chars, even at DEBUG.**

`GEMINI_API_KEY` is present but off the request path: `LLM_PROVIDER_DEFAULT` is unset in production and the code default is `openai`. Gemini is used only by the offline narrator in `pipelines/rebuild_knowledge.py`. Its key belonged to a deleted GCP project and will stop working when that project is purged — a narrator-only concern, not a production one.

## Operational rule
Any deploy / git / delete action requires explicit user approval per-action (return through the harness-engineering Phase-7 gate). Run any lint/build tooling inside containers, not host installs — this includes frontend `npm run build` / `npm run lint`.
