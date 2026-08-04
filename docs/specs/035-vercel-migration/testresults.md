# Test Results — Vercel migration

Written during Phase 6 (Verify): the record of running `testing.md`. This is the OUTPUT of
verification, not one of the docs approved at the spec gate.

- **Spec:** 035-vercel-migration
- **Run date:** started 2026-08-02; S5 scheduled-firing criterion closed 2026-08-04
- **Result:** slices 1–6 all passed; slice 7 PENDING (gated on burn-in ≥ 3 days, satisfied 2026-08-05)

## Per criterion

| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| S1: ≥ 10 SSE events with incremental arrival (≥ 3 distinct seconds) | `sse_timing_client.py` vs `https://spike-sse.vercel.app/api/spike?count=10&interval=1` | pass | 11 events, span 10.0 s, 11 distinct arrival seconds, first byte 0.258 s; `INCREMENTAL: PASS` |
| S1: ~90 s continuous stream completes untruncated with terminal event | same client, `count=90&interval=1` | pass | 91 events, span 90.1 s, 91 distinct seconds, `[DONE]` received; `INCREMENTAL: PASS` |
| S2: R2 round-trip (upload/exists/missing-404/download/list_keys/list_slugs) | heredoc script in backend container | pass | all asserts held; `ROUND-TRIP: PASS` |
| S2: GCS→R2 copy parity | `pipelines.copy_gcs_to_r2` printed summary | pass | 608 objects / 12,939,666 bytes on both sides; `PARITY OK` |
| S2: crawler incremental vs R2, no GCP creds | `docker run --rm --env-file .env` (no ADC mount), `pipelines.crawl_all` | pass | all 6 sources deduped from R2 (e.g. claude-docs 174 slugs); `{"fetched": 0, "saved": 0, "failures": []}` |
| S2: library read path from R2 | compose up + HTTP calls to `/library/*` | pass | 3 publishers / 608 posts; post detail body 27,375 chars |
| S3: cross-process session continuity | write in container A, read in fresh container B (`tcw-sessions` Upstash db, hnd1, Free plan) | pass | 3 messages + conversation_mode intact; `CONTINUITY: PASS` |
| S3: sliding TTL | `store._redis.ttl()` after write and after re-access | pass | 1800 s ceiling, refreshed on access |
| S3: MAX_TURNS trim | 25 appends then reload from Redis | pass | stored length 20 |
| S4: deployed SSE draft generation | timing client vs `tech-content-backend.vercel.app/chat/stream` | pass | 5 grounding sources + 56 tokens + done; first token 21.7 s (Cloud Run baseline: 28.7 s, identical burst shape) |
| S4: 2-turn continuity on deployed backend | 2 streamed requests + Redis inspection | pass | 4 messages, turn_count=2 |
| S4: CORS allow-list | curl with allowed/foreign Origin | pass | ACAO echoed for localhost:3000 only |
| S4: env cleanliness | `vercel env ls production` | pass | 10 vars, no GCP_/GCS_/GOOGLE |
| S5: cron endpoint auth | curl no-auth / wrong bearer / correct bearer | pass | 401 / 401 / 200 |
| S5: incremental crawl under duration cap | authorized run, response timing | pass | 5.7 s vs 300 s cap |
| S5: scheduled firing (23:00 UTC) | R2 heartbeat object written by the cron route | pass | `cron-heartbeat.json` finished_at 2026-08-03T23:03:07Z (window +3 min), fetched 2 / saved 2 / no failures, 9.5 s; 2 new raw-blog objects timestamped 23:03 UTC confirm end-to-end write |
| S6: four pages render on Vercel frontend | HTTP 200 probes + user browser check | pass | all four 200; user confirmed visuals 2026-08-02 |
| S6: full guided-writing generation over public URL | user browser e2e | pass | user confirmed, no issues 2026-08-02 |
| S7 criteria | per testing.md | PENDING | gated on burn-in ≥ 3 days + S5 cron check |

Notes: deployment ran on Vercel Python runtime (FastAPI, Fluid Compute defaults), project
`spike-sse` (throwaway — deletion queued for cleanup with per-action approval). The
hash-suffixed deployment URL and scope-suffixed domain 302 to Vercel SSO (deployment
protection); the public production domain `spike-sse.vercel.app` is the test surface —
relevant later for choosing the backend project's public URL shape.

## Failures & follow-up

(none — slice 1 clean)
