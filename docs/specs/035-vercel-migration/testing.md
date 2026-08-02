# Testing — Vercel migration

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — SSE spike (GO/NO-GO)

- [x] Deployed spike endpoint delivers ≥ 10 SSE events with observable inter-event gaps
  (incremental flush, not one buffered burst) — verify via a timing client
  (`curl -N` piped through a timestamping script; assert ≥ 3 distinct arrival seconds).
  PASS 2026-08-02 (11 events / 11 distinct seconds).
- [x] A continuous ~90 s SSE stream completes with a terminal event and no 504/truncation —
  verify via the same timed client against a spike endpoint emitting for 90 s.
  PASS 2026-08-02 (91 events / 90.1 s / `[DONE]` received).

## Slice 2 — Storage seam → R2

- [x] `gcs.py` round-trip against R2: `upload_json` → `exists` → `list_slugs` → `list_keys`
  → `download_text` all return correct values — verify via a script run inside the backend
  container (`docker compose run --rm -i backend python - <<'PY' …`; L-003).
  PASS 2026-08-02 (5/5 ops incl. missing-key 404 path).
- [x] Copy parity: object count (608 ±new crawls) and total bytes match between GCS source
  and R2 destination — verify via the copy script's printed summary from both sides.
  PASS 2026-08-02 (608 objects / 12,939,666 bytes both sides — PARITY OK).
- [x] Crawler incremental run works against R2 with no GCP credentials mounted — verify via
  `docker compose run` with the ADC mount removed; new-or-skip behavior logged per source.
  PASS 2026-08-02 (`docker run --env-file .env`, no ADC; all sources deduped against R2;
  fetched 0 / saved 0 / failures []).
- [x] Library read path serves posts from R2 locally: publisher list and one post detail —
  verify via `docker compose up` + `curl` against the local API.
  PASS 2026-08-02 (3 publishers / 608 posts; detail body_md 27,375 chars).

## Slice 3 — Sessions → Upstash Redis

- [x] Session history survives across processes (method strengthened from "two `curl` calls
  against local compose" — one warm process would pass that even with the in-memory store;
  instead: write in container process A, read in a fresh container process B, which is the
  actual serverless scenario; HTTP-level 2-turn continuity re-verified in slice 4).
  PASS 2026-08-02 (3 messages + `conversation_mode` intact in process B).
- [x] TTL is set and refreshed: key shows an EXPIRE ≈ 30 min after each access — verify via
  `store._redis.ttl()` in the test script.
  PASS 2026-08-02 (1800 s after write; back at ceiling after re-access post-sleep).
- [x] `MAX_TURNS` trim holds: after > 20 messages the stored list length stays ≤ 20 —
  verify via a scripted loop + reload from Redis.
  PASS 2026-08-02 (25 appends → stored length 20).

## Slice 4 — Backend on Vercel

- [x] Acceptance 1: full draft generation streams end-to-end on the deployed URL with
  incremental delivery — verify via a timing client against `/chat/stream` with a live prompt.
  PASS 2026-08-02 (session/tool_call/5 sources/56 tokens/done; first token 21.7 s;
  token burst at one instant MATCHES the Cloud Run baseline exactly — same request against
  the live Cloud Run URL: 44 tokens, span 0.0 s — app behavior, not platform buffering;
  platform incrementality separately proven by slice 1).
- [x] Acceptance 3 on the deployed backend: 2-turn continuity — verify via two streamed
  requests sharing session_id + Redis state inspection.
  PASS 2026-08-02 (4 messages user/assistant×2, turn_count=2 — the chat.py finally-save
  works deployed).
- [x] CORS: request with an allow-listed origin gets matching `Access-Control-Allow-Origin`;
  a foreign origin does not — verify via `curl -H "Origin: …"` twice.
  PASS 2026-08-02 (localhost:3000 echoed; evil.example.com no ACAO). Frontend Vercel origin
  is added in slice 6 (deviation: CORS reduction deferred until that origin exists).
- [x] No GCP env vars or `google-cloud-storage` usage in the deployed project — verify via
  Vercel env listing.
  PASS 2026-08-02 (10 vars: LLM keys + S3_* + UPSTASH_* only; zero GCP_/GCS_/GOOGLE names).

## Slice 5 — Crawler cron

- [x] Endpoint auth: no/wrong bearer → 401; correct `CRON_SECRET` → 200 and a crawl runs —
  verify via `curl` ×2.
  PASS 2026-08-02 (401 / 401 / 200 with result JSON).
- [x] Manual full incremental run completes < 300 s — verify via logged wall time in the
  response/logs.
  PASS 2026-08-02 (`duration_seconds: 5.7`, fetched 0 / saved 0 / failures []).
- [ ] Scheduled firing: next-day Vercel cron log entry exists and R2 shows the run's
  objects (or logged skips) — verify via Vercel dashboard logs + `list_keys` next day.
  PENDING (owner: next-day check after 23:00 UTC 2026-08-02).

## Slice 6 — Frontend + e2e

- [ ] `/`, `/research`, `/slide`, `/workspace` all render on the frontend Vercel URL —
  verify via browser (user) + HTTP 200 checks.
  HTTP part PASS 2026-08-02 (all four 200 on tech-content-frontend.vercel.app);
  visual render check PASS 2026-08-02 (user, in browser: no issues reported).
- [ ] Full guided-writing generation succeeds over the public URL (SSE through CORS) —
  verify manually in the browser (user), including the progress timeline behavior.
  PASS 2026-08-02 (user, in browser: full guided-writing generation over the public URL,
  no issues reported; backend ACAO for the Vercel frontend origin verified by curl).

## Slice 7 — Cutover & teardown

- [ ] Burn-in: ≥ 3 days with no SSE failures, cron misses, or session amnesia — verify via
  Vercel logs review at day ≥ 3.
- [ ] After approved deletions: `gcloud run services list` shows only `craftmend-api` +
  `lpc-backend`; jobs/scheduler/AR/bucket queries return not-found for tech-content
  resources — verify via `gcloud` list commands.
- [ ] Old Cloud Run URLs no longer serve the app — verify via `curl` (404/refused).
- [ ] Rotated keys: old OpenAI/Anthropic/Serper/Gemini keys revoked, new ones live only in
  Vercel env — verify via provider dashboards + a successful generation post-rotation.
