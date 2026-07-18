# Fallback — Qiita variance-decomposition chart

Written before implementation, while calm. Executed on a circuit-breaker trip or a post-ship
failure.

## Blast radius

Only the new local research-report figure can misstate the published variance decomposition;
existing data, analyses, reports, and product behavior are unaffected.

## Detection

- The script fails to run in Docker.
- The displayed proportions do not match the Phase 3 JSON or do not total 100.0% after rounding.
- Visual inspection shows clipped, missing, or ambiguous labels.

## Rollback procedure

1. Stop using the new PNG in presentation or report material.
2. If a replacement is needed, correct the new script and regenerate the new artifact after a
   revised spec is approved.
3. Do not remove any file without the user's explicit per-action deletion approval.

## Verified

- [ ] Procedure actually executed or rehearsed at least once.
