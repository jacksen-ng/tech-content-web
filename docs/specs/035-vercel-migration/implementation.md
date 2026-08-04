# Implementation — Vercel migration

- **Proposed branch:** `feat/vercel-migration` (creation is a git action — per-action approval at Phase 8)

## Prerequisites (Phase 0 status)

- Cloudflare account — created 2026-08-02 (user). R2 activation requires a payment method
  on the account before the first bucket exists.
- wrangler CLI — user installs and runs `wrangler login` (pending). Bucket:
  `wrangler r2 bucket create tech-content-web-raw` (name kept from GCS for config parity);
  the dashboard works equally.
- R2 S3 credentials — dashboard → R2 → Manage R2 API Tokens → Object Read & Write scoped
  to the bucket; yields `S3_ACCESS_KEY_ID` / `S3_SECRET_ACCESS_KEY`; endpoint is
  `https://<account_id>.r2.cloudflarestorage.com`.
- Vercel — CLI already installed on this machine; user runs `vercel login` (pending).
  The Vercel MCP in this session is unauthenticated, so all deploys go through the local CLI.
- Upstash Redis — attached via Vercel Marketplace during slice 3 (no separate signup).
- rclone is not installed — the one-time GCS→R2 copy runs as a python script inside the
  backend Docker image (repo tooling convention), never host pip.

## Slices

1. **SSE spike (GO/NO-GO gate)** — deploy a minimal FastAPI SSE endpoint as a Vercel Python
   Function (scratch entrypoint, throwaway Vercel project acceptable). Verify events arrive
   incrementally (not buffered into one flush) and a 90 s stream survives untruncated.
   NO-GO → stop the spec, execute fallback plan B (see fallback.md §2). Surfaces: deploy
   config only. Skill: tcw-cloud-infra.
2. **Storage seam → R2** — rewrite `core/gcs.py` on boto3 (`exists`→head_object,
   `upload_json`→put_object, `list_slugs`→paginated list, new `list_keys(prefix)` +
   `download_text(key)`); adapt `library/index.py` (`_refresh` + `_parallel_load` operate on
   keys, `post_detail` uses `download_text`) and `analyzer/storage.py` (`load_all_posts`);
   `config.py` gains `S3_ENDPOINT_URL` / `S3_BUCKET` / `S3_ACCESS_KEY_ID` /
   `S3_SECRET_ACCESS_KEY`; `requirements.txt` swaps `google-cloud-storage` for `boto3`
   (§4 provenance gate + install approval first); `docker-compose.yml` drops the gcloud ADC
   mount in favor of `.env` S3 vars; `scripts/analyze.sh` likewise; one-time copy script
   GCS→R2 with object-count + byte parity output. All verification in Docker (L-001, L-003).
   Surfaces: backend core/library/analyzer, compose, scripts. Skills: tcw-backend,
   tcw-data-knowledge.
3. **Sessions → Upstash Redis** — re-implement `chat/session_store.py` behind the identical
   surface (`get_or_create(session_id)`, `Session.append`, `conversation_mode`, `turn_count`);
   Session serialized as JSON under `session:{id}` with `EXPIRE` 30 min refreshed on access;
   `MAX_TURNS` trim preserved; add `upstash-redis` (§4 gate + approval). Callers in `api/`
   unchanged. Surfaces: backend chat. Skill: tcw-backend.
4. **Backend Vercel packaging** — ASGI entrypoint + `vercel.json` for the backend project
   (Python 3.12 runtime, Fluid Compute defaults); set env vars in the Vercel project; update
   `api/main.py` CORS to the frontend origin + localhost; deploy; run acceptance 1–3 against
   the deployed URL. Surfaces: backend api, deploy config. Skills: tcw-backend,
   tcw-cloud-infra.
5. **Crawler cron** — `GET /api/cron/crawl` (401 unless `Authorization: Bearer $CRON_SECRET`)
   wrapping `pipelines.crawl_all`; `vercel.json` `crons` entry `0 23 * * *`; measure wall
   time against the 300 s cap. Replaces the Cloud Run Job + Scheduler pair. Surfaces:
   backend pipelines/api, deploy config. Skills: tcw-backend, tcw-cloud-infra.
6. **Frontend project + e2e** — Vercel project rooted at `frontend/`; `NEXT_PUBLIC_API_URL`
   env; deploy; full demo pass (acceptance 5). Surfaces: none in code. Skill: tcw-frontend
   (verification only).
7. **Cutover, teardown, docs** — burn-in ≥ 3 days with the Vercel stack as primary; then
   per-resource GCP removal (2 services, crawler job, scheduler job, AR repo, bucket — each
   delete individually approved), rotate all API keys and retire `GCP_SA_KEY` +
   `gh-deployer-key.json`; delete the 4 deploy workflows ON THE BRANCH (approved per file)
   and merge to main so the workflow removal lands atomically with the migration code —
   merging earlier would trigger the GCP deploys against a platform missing the new env
   vars; THEN connect both Vercel projects to the GitHub repo (Git integration, Root
   Directory `backend/` and `frontend/`) so push-to-main deploys and branches get preview
   environments (user request 2026-08-02: CI/CD targets Vercel; Cloudflare has no deploy
   target — R2 is runtime storage via env credentials). Write `docs/deployment-vercel.md`,
   mark `deployment-gcp.md` + `migration-oci-proposal.md` superseded, update
   tcw-cloud-infra skill + CLAUDE.md §1 + auto-memory. Skills: tcw-cloud-infra.

Slice order is dependency-driven: 1 gates everything; 2–3 are local-first and GCP-neutral;
4–6 go live in parallel with the untouched GCP production; 7 is the only destructive slice.

## Authorized Tier-2 actions

Implementation edits per the slices above; local Docker builds/runs for verification; Vercel
project creation and env configuration (frontend + backend projects, non-destructive); R2
bucket + Upstash database creation on free tiers; the one-time data copy (additive); doc
edits under `docs/`. NOT covered (per-action approval each): every git action, every file or
cloud-resource deletion, every dependency install, DNS/domain changes.

## Deviation log

- 2026-08-02 (slice 2): `requirements.txt` transitionally ADDS `boto3` alongside
  `google-cloud-storage` instead of swapping — the one-time copy pipeline needs both SDKs in
  the image. `google-cloud-storage` removal moves to slice 7 (GCS retirement). Intent
  unchanged (final state is still the swap).
- 2026-08-02 (slice 2): user's `.env` provides R2 credentials under `CLOUDFARE_*` names;
  appended `S3_*` alias lines (same values) rather than renaming config — config stays
  cloud-neutral per the delegated decision.
- 2026-08-02 (slice 3): one caller line added in `api/routes/chat.py` (`sessions.save(session)`
  in the stream's `finally`) — the `turn_count += 1` there mutates a scalar after the last
  append, which write-through-on-append cannot persist. Requirement said "callers unchanged";
  this one-line explicit save is the minimal correct deviation, logged here.
- 2026-08-02 (slice 4): the planned `vercel.json` rewrite (`/(.*)` → `/api/index`) is GONE —
  Vercel's current backend-framework behavior passes the rewritten DESTINATION path to the
  app (build log warning), which 404'd every route. Replaced by zero-config FastAPI
  detection with a root `main.py` entrypoint; `api/index.py` remains as a harmless stub
  (cleanup candidate at slice 7, its removal is a delete needing approval).
- 2026-08-02 (slice 4): CORS reduction deferred to slice 6 — the frontend Vercel origin does
  not exist yet, and removing the Cloud Run aliases now would break the still-live GCP
  frontend during the parallel-run window.
