# Fallback — Vercel migration

Written before implementation. Executed (with per-action approvals) on a circuit-breaker trip
or a post-ship failure.

## Blast radius

Demo availability for the advisor and seminar juniors. No data-destructive step exists before
slice 7: the GCS bucket, Cloud Run services, and all GCP workflows stay live and untouched
through slices 1–6, and the R2 copy is additive. Worst pre-cutover case: the Vercel track
stalls and the public demo simply continues serving from Cloud Run. Worst post-cutover case:
Vercel stack fails after GCP teardown — recovery is redeploy-from-git (see §3).

## Detection

- SSE hangs, one-burst buffering, or 504s on the Vercel backend (slice-1 symptoms recurring).
- `FUNCTION_INVOCATION_FAILED` / memory errors in Vercel runtime logs.
- Session amnesia: workspace chat loses context between turns (Redis creds/limits).
- Cron misses: no cron log entry or no new/skipped-object logging after 23:00 UTC.
- Hobby limit pause notice on either Vercel project.

## Rollback procedure

1. **Slices 1–6 (pre-cutover) failure:** stop the failing slice; the public demo is still the
   untouched Cloud Run deployment — nothing to restore publicly. Revert the branch work
   (each git revert/branch delete separately approved).
2. **Slice-1 NO-GO (SSE unviable on Vercel Python):** adopt plan B — Vercel frontend + OCI
   backend VM per `docs/migration-oci-proposal.md` (decisions researched: PAYG, Tokyo,
   Caddy). Slice 2 (R2 storage seam) carries over unchanged; slice 3 (Redis) becomes
   unnecessary (single-process VM) and is reverted.
3. **Post-cutover failure (GCP already torn down):** redeploy to Cloud Run from git history —
   the 4 workflows and `bootstrap-gcp.sh` remain in history; restore via git revert of the
   deletion commit (approval), re-run bootstrap, re-point `NEXT_PUBLIC_API_URL`. Corpus:
   re-copy from R2 (now the source of truth) or re-crawl (corpus is regenerable). This path
   is why burn-in (≥ 3 days) precedes any deletion.
4. **Redis outage only:** app degrades to per-request sessions (`get_or_create` returns a
   fresh session) — demo remains usable single-turn while creds/limits are fixed.
5. **R2 outage only:** library/crawler paths degrade; chat generation without corpus
   grounding still runs. Restore = fix creds; data loss impossible while GCS copy exists
   (pre-slice-7) or via re-crawl (post).

## Verified

- [ ] procedure actually executed or rehearsed at least once
