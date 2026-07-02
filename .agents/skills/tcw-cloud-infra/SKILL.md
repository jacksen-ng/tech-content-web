---
name: tcw-cloud-infra
description: Cloud and deployment domain context for tech-content-web. Load when working on Cloud Run services/jobs, GitHub Actions deploy workflows, CORS, GCS buckets, Secret Manager, the crawler Job/Scheduler, or anything in .github/workflows or scripts/bootstrap-gcp.sh. Covers GCP layout, the CORS double-alias gotcha, the per-target workflow split, secrets discipline, and Cloud Run constraints.
---

# tcw-cloud-infra

> **Snapshot — verify before trusting.** Resource names, flags, and file paths below are point-in-time, and cloud state can change outside the repo. Per harness-engineering Phase 3.5, Read the live workflow/script (and, when it matters, confirm with `gcloud ... describe`) before acting; if it has drifted, the live config wins — update this skill.
> **Ground-truth anchors:** workflows `.github/workflows/{deploy-backend,deploy-frontend,deploy-crawler,deploy}.yml` · bootstrap `scripts/bootstrap-gcp.sh` · CORS allow-list `backend/api/main.py` · backend Dockerfile/`requirements.txt` · `docs/deployment-gcp.md`.

## Platform
GCP project `tech-content-web`, region **`asia-northeast1` (Tokyo)**. Cloud Run (scale-to-zero, pay-per-request). **No database in v1** — all persistence is files in Cloud Storage. Cloud SQL is reintroduced only if relational state becomes necessary (see tcw-db).

## Deployed resources
| Resource | Name | Notes |
|---|---|---|
| GCS bucket | `tech-content-web-raw` | `raw-blogs/`, future `knowledge-reports/`, `search-cache/` |
| Artifact Registry | `tech-content-web` | Hosts `backend` + `frontend` images; crawler Job reuses `backend` image |
| Cloud Run Service | `tech-content-backend` | FastAPI. Started by overriding `--command=uvicorn --args=api.main:app …` (Dockerfile CMD stays the crawler entry). `min-instances=1`, `max-instances=10`, `memory=1Gi`. Two URL aliases — both must be in CORS allow-list. |
| Cloud Run Service | `tech-content-frontend` | Next.js, built with `NEXT_PUBLIC_API_URL` from `gcloud run services describe` of the backend. `min-instances=1`, `max-instances=10`, `memory=512Mi`. |
| Cloud Run Job | `crawler` | **No `--command` override** (bootstrap ~L269) — relies on `Dockerfile CMD = python -m pipelines.crawl_all`. Do NOT change the default CMD; override per-deploy-target instead. `task-timeout=1800s`, `memory=512Mi`, SA `crawler-runtime`. |
| Cloud Scheduler | `crawler-daily` | Cron `0 23 * * *` UTC → POSTs the Job runtime API |
| Secrets | `gemini-api-key`, `serper-api-key` | crawler Job mounts these via `--set-secrets`. The backend Service gets `OPENAI_API_KEY` (+ `GEMINI_API_KEY`, `SERPER_API_KEY`) injected as plain env vars from GitHub Actions secrets via `--set-env-vars`. |

## CORS gotcha (caused a real first-deploy failure)
Cloud Run assigns **two URL aliases** per service: the legacy `*-{hash}-{region-code}.a.run.app` and the newer `*-{project-number}.{region}.run.app`. **Both** must appear in `backend/api/main.py` `allow_origins` because the browser may pick either. Localhost `http://localhost:3000` is included for `docker compose up`. `allow_origins` is NOT `["*"]` — keep the explicit list.

## Deploy workflow split (`.github/workflows/`)
One workflow per Cloud Run target, each gated by its own `paths:` filter so a frontend-only change doesn't rebuild backend/crawler. Auths via SA JSON key in repo secret `GCP_SA_KEY` (WIF migration deferred). Legacy monolithic `deploy.yml` kept as `workflow_dispatch`-only fallback.
- `deploy-backend.yml` watches `backend/api/**`, `backend/agents/**`, `backend/chat/**`, `backend/analyzer/**`, `backend/library/**`, `backend/search/**`, `backend/core/**`, `backend/Dockerfile`, `backend/requirements.txt`.
- `deploy-crawler.yml` watches `backend/scraper/**`, `backend/pipelines/**`, `backend/core/**`, `backend/library/**`, `backend/Dockerfile`, `backend/requirements.txt`. Shared paths trigger both (shared image).
- `deploy-frontend.yml` watches `frontend/**` only. Looks up backend URL via `gcloud run services describe` (no `needs:` on backend job) so it deploys independently.

**Filter-width asymmetry (gotcha).** `deploy-frontend` uses the broad `frontend/**`, so ANY file under `frontend/` — including non-code like `frontend/AGENTS.md` — triggers a frontend redeploy. `deploy-backend`/`deploy-crawler` use narrow per-subdir globs (`backend/api/**`, `backend/scraper/**`, …), so files at `backend/`'s root (e.g. `backend/AGENTS.md`) do NOT trigger them. Expect a (harmless, no-behavior-change) frontend rollout when committing docs under `frontend/`. Verified 2026-05-29: committing `frontend/AGENTS.md` triggered deploy-frontend.

## Cloud Run constraints to respect
- **Stateless** — local disk vanishes on cold start; durable state goes to GCS / Secret Manager (/ Cloud SQL when reintroduced).
- **Listen on `$PORT`** — bind to the injected env var, never hardcode.
- **Cold-start sensitivity** — heavy top-level imports hurt p99; lazy-init LLM client and any pools. Keep `min-instances=1` during advisor demo windows.
- **Request timeout** default 5 min (max 60) — stream early, don't buffer the whole response.
- **Concurrency** default 80 req/instance — fine for demo.

## Secrets discipline
Credentials are injected as env vars at deploy: `GEMINI_API_KEY`, `SERPER_API_KEY`, `OPENAI_API_KEY` (plus the non-secret `OPENAI_MODEL`, default `gpt-4o`). The backend Service reads them from GitHub Actions secrets via `--set-env-vars`; the crawler Job mounts `gemini-api-key` / `serper-api-key` from Secret Manager via `--set-secrets`. `.env` is local-dev only and gitignored. **Never log a full key — mask all but the last 4 chars, even at DEBUG.**

One-time bootstrap: `scripts/bootstrap-gcp.sh`; walkthrough in `docs/deployment-gcp.md`.

## Operational rule
Any deploy / git / delete action requires explicit user approval per-action (return through the harness-engineering Phase-7 gate). Run any lint/build tooling inside containers, not host installs.
