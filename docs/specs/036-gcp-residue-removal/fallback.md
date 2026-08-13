# Fallback — GCP residue removal

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius

Ordered by consequence, not by slice number.

1. **The nightly crawl (slice 4).** `/cron/crawl` → `run_all` → `scraper.storage.save_post`
   → the object-store module. A partial rename breaks the 23:00 UTC crawl. Because the
   crawl runs once a day and the endpoint returns 401 to anything without `CRON_SECRET`,
   a break is invisible until the next morning's heartbeat. This is the only slice that
   can damage a production behaviour.
2. **The library/search surface (slice 4).** `library/index.py` reads the corpus through
   the same module; a break here degrades `/library` responses at request time — visible
   immediately, unlike the crawl.
3. **Local developer tooling (slice 3).** `scripts/analyze.sh` and `docker compose up`.
   Already broken today, so a failed rewire returns to the status quo rather than
   regressing anything.
4. **Future agent context (slice 5).** Wrong or over-scrubbed context documents misdirect
   later tasks. Slow-acting, no runtime effect.
5. **Nothing.** Slices 1 and 2 remove code that has no live caller. No user-facing
   surface, no data.

**No R2 data is written or deleted by any slice.** The verification steps that touch R2
are read-only (`list_keys`, `exists`, `download_text`).

## Detection

- **Crawl:** `cron-heartbeat.json` in R2 — its `finished_at` should advance to the current
  date after 23:00 UTC, with `failures: []`. A stale `finished_at`, or a non-empty
  `failures`, means the crawl broke.
  `curl -s --aws-sigv4 "aws:amz:auto:s3" --user "$S3_ACCESS_KEY_ID:$S3_SECRET_ACCESS_KEY" "$S3_ENDPOINT_URL/$S3_BUCKET/cron-heartbeat.json"`
  Do not wait for the schedule to find out: slice 4's testing.md criteria import the whole
  cron chain explicitly for this reason.
- **App:** `curl -s -o /dev/null -w "%{http_code}" https://tech-content-backend.vercel.app/health`
  → expect 200. A rename that breaks an import surfaces as a Vercel function crash, so
  this catches slices 2 and 4 within a deploy.
- **Build:** the Vercel deploy log. A missing module or a removed-but-still-referenced
  setting fails the build rather than the runtime.
- **Local tooling:** `docker compose config --quiet` and a real `scripts/analyze.sh` run.

## Rollback procedure

Every git action and every delete below still needs its own approval when executed.

1. **Nothing is committed yet** (Phase 8 has not run): `git checkout -- <path>` for edited
   files, and `rm` the newly created `backend/core/object_store.py`. Deleted files come
   back with `git checkout -- <path>` because they are tracked — **except
   `gh-deployer-key.json`, which is gitignored and was never committed. Once deleted it
   cannot be restored from this repo.** That is accepted: the service account it
   authenticated was destroyed with the GCP project, so the file is a dead credential and
   restoring it would have no value.
2. **Committed but not pushed:** `git revert <sha>` for the offending slice's commit.
   Slices are committed separately precisely so slice 4 can be reverted without losing the
   deletions in slices 1–2.
3. **Pushed and deployed, crawl broken:** revert the slice-4 commit and push; Vercel's Git
   integration redeploys automatically. The crawl is idempotent — sources skip slugs
   already present in R2 (`list_slugs` dedup), so a missed night self-heals on the next
   run and no data is lost, only delayed.
4. **Emergency, cause unknown:** `git revert` the whole spec's commit range back to
   `d768862` (the commit this spec branches from). All five slices are additive-or-removal
   only; nothing carries a migration that would need reversing.

There is no data reversal step, no feature flag, and no previous deployment revision to
restore beyond the standard Vercel redeploy — a consequence of the spec touching no data
and no user-facing behaviour.

## Verified

- [ ] procedure actually executed or rehearsed at least once
