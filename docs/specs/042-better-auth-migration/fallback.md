# Fallback — Better Auth migration

## Blast radius

Auth configuration, database or delivery failures can prevent workspace entry or generation. Wrong JWT deployment pairing rejects all requests. An ownership defect could expose conversation history. Incorrect identity import can reset per-user continuity or reactivate a disabled account. Cross-account browser state can mix drafts. Two-hop SSE can fail even if both builds pass. Public pages, corpus, AI configuration and existing daily fuse should remain independent.

## Detection

Monitor redacted request/send/verify failure categories, 401 versus 503 counts, provider acceptance and delivery, database/Redis errors, stream first-chunk/completion/cancellation, identity reconciliation and fuse behavior. Never log credentials, full email addresses or login URLs. No monitoring automation or alert delivery has been created.

## Before production cutover

If the conditional dependency maintenance is approved, keep its candidate workspace/volume separate from the working proof service until verification passes. A failed candidate remains unpublished with its evidence retained; no automatic Git, volume deletion or production rollback is implied. See security-remediation.md.

Keep existing production deployments serving Supabase. Prepare changes additively and use isolated test DB/mail. If the library proof fails, retain the failed evidence and stop the affected slice; do not silently replace the architecture. Do not delete new tables or legacy browser data as a rollback shortcut.

## Rollback procedure

1. Pause new generation and auth issuance, preserve editor save/copy access and drain admitted streams. Authentication mode and admissions pause are independent controls.
2. Identify the rehearsed compatibility deployment pair. It must retain `chat:v2:` owner checks and the original generation counter namespaces; the original ownerless release is not an acceptable rollback target.
3. Verify the reconciled imported-ID allowlist and independently retained current status/revocation journal. If either is unavailable or stale beyond a reconcilable window, keep admissions paused.
4. Restore the compatible frontend/backend pair together under the required release authorization. Require fresh old-provider login; do not translate new sessions into old sessions. Restrict admissions to imported, currently permitted identities. Temporarily deny new-only accounts with recovery guidance.
5. Probe login, owner isolation, fuse behavior and incremental streaming, then resume only after checks pass. Keep new tables, identity mapping, chat records, counters and drafts intact for forward recovery.
6. Diagnose/rehearse the forward fix using the preserved evidence. Git revert/push, DNS reversal or destructive data changes need their explicit applicable scope; no such operations are currently authorized.

## After Supabase retirement

Recovery uses a prior compatible Better Auth release, mail service recovery and a tested Neon restore. Restore to isolation first. Ensure matching library secret/signing-key material; revoke restored sessions and outstanding links, replay the newest status/deletion/revocation journal, reconcile post-backup identities and verify before exposing the restored DB. A database backup alone cannot prove latest revocation status.

## Retention and cleanup

Propose seven days of inactive Supabase standby after successful cutover; decide the actual retirement checkpoint from observed health and provider access. Runtime new-auth traffic must not use Supabase during standby. Do not delete the Supabase project, keys, exports, legacy files or localStorage without applicable scope. Encrypt temporary identity exports outside the repository and set an explicit retention deadline with the operator. Do not create a recurring cleanup job without the requested scope.

## Verified

- [ ] Isolated rollback executed with imported/new-only/disabled identities.
- [ ] Restore executed without resurrecting sessions or blocked users.
- [ ] Real deployment pair and operational recovery prerequisites recorded.

The storage-independent restore core passed a local PostgreSQL database-copy exercise with a separate encrypted fixture state file. Old sessions/links expired, post-copy restrictions and new identities were reconciled, and invalid/stale/conflicting state was rejected. This is partial T15 evidence, not an actual Neon restore or an operational recovery with a continuously maintained external journal. No operational rollback, cloud restore or production migration has been executed yet.
