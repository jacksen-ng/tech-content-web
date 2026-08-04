# Requirement — Vercel migration (GCP Cloud Run → Vercel)

- **Status:** implemented <!-- 2026-08-04: slice 7 executed — GCP resources deleted (scheduler, crawler job, both services, AR repo, both buckets), workflows removed, merged to main -->


- **Spec:** 035-vercel-migration

## Problem / why now

The GCP coupon funding this project is expiring. A billing audit (2026-08-02, this spec's
intake) verified the real cost driver: both Cloud Run services run `min-instances=1` and bill
idle time 24/7 (`billable_instance_time` = 1.0 s/s measured; ~$23/month for this project's two
services at published Tokyo rates). The user's direction is to consolidate the entire app onto
Vercel — the frontend's native platform and the user's primary stack — eliminating servers, VM
ops, and deploy CI entirely. This supersedes `docs/migration-oci-proposal.md` as the chosen
path; the OCI plan remains the documented contingency (see fallback.md).

Platform viability was verified against current Vercel documentation during intake: Fluid
Compute gives all plans a 300 s max duration (fits the 60–90 s SSE generation streams), SSE
streaming is zero-config, FastAPI is supported on the Python runtime, Hobby includes daily
cron jobs, and Vercel explicitly requires external stores for cross-request state (hence the
session-store change below).

## In scope

- Storage seam: `backend/core/gcs.py` rewritten on boto3 against Cloudflare R2 (S3-compatible);
  adapt the 3 `get_bucket()` call sites; one-time data copy (12.9 MB, 608 objects).
- Session store: `backend/chat/session_store.py` from in-process memory to Upstash Redis
  (Vercel Marketplace), preserving the existing function surface and TTL semantics.
- Backend packaged as a Vercel Python Function (FastAPI on Fluid Compute, Hobby plan).
- Crawler as a Vercel Cron hitting a `CRON_SECRET`-protected endpoint (daily 23:00 UTC).
- Frontend as a Vercel project (no code change; `NEXT_PUBLIC_API_URL` env only).
- CORS allow-list reduced to the frontend's Vercel origin + localhost dev ports.
- Retirement of the 4 GitHub Actions deploy workflows (file deletions per-action approved).
- Post-cutover per-resource GCP teardown (each delete per-action approved) + key rotation.
- Documentation/skill updates after cutover (`deployment-vercel.md`, tcw-cloud-infra, CLAUDE.md).

## Out of scope

- `craftmend-api` / `lpc-backend` (same GCP project, different apps) — untouched by teardown.
- Any UI/UX change; any agent-loop, provider, or prompt change; login/user accounts.
- OCI account or provisioning (contingency only, not exercised).
- The optional `min-instances=0` stopgap on GCP during the migration window — independent
  one-command action, not gated by this spec.
- `rebuild_knowledge` scheduling — confirmed unscheduled (manual via `scripts/analyze.sh`);
  it only gets R2 credentials instead of the ADC mount.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** no code change. `NEXT_PUBLIC_API_URL` becomes the backend Vercel project
  URL, set as a Vercel env var per environment. Demo URL becomes the frontend project's
  `*.vercel.app` domain (custom domain optional later).
- **Backend/API:** no route or SSE-contract changes. `core/gcs.py` rewritten behind the same
  functions (`exists` / `upload_json` / `list_slugs` / `raw_blog_key`) plus two new helpers
  (`list_keys(prefix)`, `download_text(key)`) replacing the leaked `get_bucket()`; callers
  `scraper/storage.py`, `scraper/sources/base.py`, `scraper/sources/anthropic.py` unchanged;
  `library/index.py` (`_refresh`, `_parallel_load`, `post_detail`) and `analyzer/storage.py`
  (`load_all_posts`) adapted to the new helpers. `chat/session_store.py` re-implemented on
  Upstash Redis behind the identical surface (`get_or_create`, `Session.append`, TTL 30 min,
  `MAX_TURNS` trim). `api/main.py` CORS list updated. New ASGI entrypoint/config for Vercel.
  No quality-number surface touched.
- **Data/DB:** object layout `raw-blogs/{source}/{date}/{slug}.json` preserved byte-for-byte
  on R2; one-time copy GCS→R2 with count/bytes parity check; crawler cadence unchanged (daily
  23:00 UTC within Hobby's cron window); locked sources untouched. Sessions move from process
  memory to Redis with identical TTL semantics (30 min sliding).
- **Cross-cutting:** new deps `boto3`, `upstash-redis` (both through the /coding-standards §4
  provenance gate before landing in `requirements.txt`). Secrets move to Vercel project env
  vars (OPENAI / ANTHROPIC / GEMINI / SERPER keys, R2 `S3_*` creds, `UPSTASH_REDIS_REST_URL`
  / `UPSTASH_REDIS_REST_TOKEN`, `CRON_SECRET`); rotation at cutover. Observability via Vercel
  runtime logs. Rollout keeps GCP fully live until the burn-in completes; blast radius is demo
  availability only — no destructive step before slice 7.

## Acceptance criteria

1. The deployed Vercel backend streams a full SSE generation (draft mode with grounding)
   end-to-end with incremental delivery and no truncation, completing well under 300 s.
2. Corpus reads (library endpoints) and crawler writes work against R2 with no GCP
   credentials present in the environment.
3. Multi-turn chat on the deployed backend retains context across ≥ 2 consecutive turns
   (session continuity via Redis), with the 30-minute TTL applied.
4. The daily cron triggers the crawl; an incremental run completes in < 300 s and writes
   (or correctly skips) objects on R2.
5. The frontend Vercel deployment serves `/`, `/research`, `/slide`, `/workspace`, and a full
   workspace generation succeeds over the public URL.
6. After teardown: all `tech-content-*` GCP resources (2 services, crawler job, scheduler job,
   AR repo images, GCS bucket) are removed; `craftmend-api` and `lpc-backend` are untouched.

## Delegated decisions

- **D1 storage = Cloudflare R2** (S3-compatible, 10 GB free tier vs 12.9 MB corpus, zero
  egress fees, cloud-neutral — the storage seam survives any future compute move).
- **Redis = Upstash via Vercel Marketplace**, using the official `upstash-redis` REST client
  (connection-free, serverless-friendly; `redis-py` is the fallback if the REST client
  fails provenance or capability checks).
- **Two Vercel projects** off the monorepo (`frontend/` and `backend/` root directories).
  Frontend calls the backend URL directly with CORS; a Next.js rewrite proxy was rejected
  because proxy buffering risk on long SSE streams is the exact failure the spike exists to
  avoid.
- OCI-track decisions (home region, PAYG, Caddy, GHCR) — moot, dropped.

## Open questions

(none)
