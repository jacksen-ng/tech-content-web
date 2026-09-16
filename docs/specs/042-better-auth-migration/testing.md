# Testing — Better Auth migration

Executed evidence and remaining subcases are recorded in `testresults.md` (2026-09-16). A partial criterion stays unchecked. Run scripts, tests, audits, lint and build in containers; mocked provider success is not live delivery. Recreate built services before browser verification.

## Slice 1 — Library proof

- [x] T1: Installed version and enabled schema/plugins match pins; generate and apply schema to a fresh isolated PostgreSQL database, inspect actual constraints and migration repeat behavior; run registry checks and before/after npm audit. Record existing versus introduced advisories.
- [x] T2: Real library request/verify/session calls work with an imported UUID; integration fixture captures mail in memory, verifies the stored verification identifier is a hash and sanitized HTTP responses contain no credentials. Read database session expiry and Cookie attributes to prove fixed seven-day policy.
- [x] T3: Submit the same token concurrently from separate requests/processes; exactly one success. Test expiry, wrong token, consumed token, sibling links and fault injection after consume. Assert failed later session creation requires a fresh link, without falsely claiming a whole-flow transaction.

## Slice 2 — Auth boundaries and delivery

- [x] T4: HTTP test matrix exercises methods, encoded/trailing/alternate raw library paths, foreign/missing Origin, absent action header, wrong content type and hostile redirect variants. Assert no raw verify GET, token/signing or unfiltered session path is exposed; GET/HEAD mail scanners never consume a token.
- [x] T5: Two users alternate session/verify requests against the same route; assert no credential headers/bodies and no cached identity reuse, correct multiple Cookie propagation, expiry, logout, database revocation and disabled-user enforcement. Inject database failure to prove 503, not anonymous success or false logout.
- [x] T6: Multi-instance parallel requests exercise email/IP/global budgets and cooldown. Force Redis outage to prove fail-closed sending. Test forged forwarded-IP headers, provider timeout/idempotency behavior, lower configured provider cap and generic account responses.
- [ ] T7: After sender and inbox authorization, send one real login email; record Resend acceptance and actual receipt separately, confirm SPF/DKIM status, disabled tracking and fragment survival in a real mail client. Never log the link/token or message body.

## Slice 3 — Backend and bridge

- [x] T8: Python tests use real signed fixtures to reject missing/forged bridge, invalid signature, wrong algorithm/issuer/audience, empty subject, expired/future/overlong token and Supabase token. Verify JWKS outage versus bad-key behavior, bounded refresh, valid key rotation and no acceptance using identity headers alone.
- [x] T9: Redis-backed A/B tests create a record as A, read/update as A from a fresh process, then attempt read/write/TTL refresh as B. Assert rejection before the generation counter and before model invocation; test corrupt records, storage outage, unknown supplied IDs and old ownerless keys without claiming ownership.
- [x] T10: Bridge integration asserts trusted reconstructed headers, fixed destination, fresh revoked/status checks and unchanged ChatRequest/SSE events. A timed upstream fixture emits separated chunks; assert arrival before completion, cancellation and upstream errors without buffering or automatic paid retry.

## Slice 4 — Browser regressions

- [ ] T11: Browser flows cover login, cross-browser confirmation, repeat/expired link, close/reopen, logout and same-origin two-tab focus/account changes. Inspect response headers/storage for token leakage and verify direct backend bypass fails.
- [ ] T12: Seed both old storage keys and a draft in the editor; force 401/503 and switch users mid-stream. Assert original bytes retained, editable/saveable text preserved, no new-account autosave of old content, no late stream mutation and explicit-only import. Export must contain the actual draft.

  Supplemental client-boundary proof: run `node --test auth-tests/client-race-proof.mjs` in the Node 24 container with the approved dependencies. Execute the actual transpiled hook and SSE parser with a deterministic hook scheduler and a transport that ignores abort. Deliver response headers, events and failures after auth loss/unmount or a resumed request; compare full visible state, and prove a guard-removal negative control is detected. This unit harness does not substitute for React/browser scheduling, editor/storage behavior or the remaining legacy import/export browser scenarios.
- [ ] T13: Verify `/`, `/research`, `/slide`, `/library` without login and both guided workflows after login. Run frontend container build/lint and relevant backend regression tests. No unrelated thesis/provider behavior changes.

## Slice 5 — Migration and recovery

- [ ] T14: Isolated inventory fixtures include verified/pending/banned users, normalized collisions, unsupported identities and new-only accounts. Dry-run makes no writes; apply preserves IDs/status; second apply is idempotent; reconcile every input row and unchanged generation counter keys. A final real source delta is separately required.
- [ ] T15: Rehearse restore in an isolated DB with matching/mismatched key material. Invalidate restored sessions/links before admissions, replay independent latest status/revocation journal and reconcile post-backup changes. Prove a revoked identity cannot resurrect.
  - Journal fault matrix: reject missing/incomplete/gapped records, ciphertext tampering, old directory replay and foreign origin; cover concurrent writers, intent failure before mutation, completion failure after mutation, lost upload response, new identity capture and paused authoritative reconciliation. Session admission must fail closed on journal/directory mismatch. Rehearse through the R2 transport separately from in-memory protocol tests.
- [ ] T16: Rehearse rollback with imported and new-only identities, bans/deletes after cutover and an unavailable journal. The compatible old-auth release retains ownership checks; new-only users and unverifiable status stay denied. Counters and local drafts survive.

## Slice 6 — Real platform and completion

- [ ] T17: Read first Vercel build logs and probe actual frontend-to-backend routes, cold starts, incremental SSE, cancellation/timeouts and environment isolation. Test real behavior rather than grepping minified bundles for configuration.
- [ ] T18: During agreed maintenance, record source freeze or bounded reconciled final delta, imports/status counts, matched release IDs, operator probes, unchanged fuse and resumption evidence. A hidden login form does not count as a source freeze.
- [ ] T19: In an isolated post-cleanup release, block Supabase networking and omit all Supabase settings; fresh login, generation and logout succeed. Record remaining production observation, named review-gate availability and any residual risks before marking the goal complete.

## Review method

- [x] T20 (local candidate verified; production unchanged): Execute security-remediation.md's provenance, audit comparison, Node 24 build and focused auth/browser regression matrix against an isolated candidate. Confirm the Better Auth/pg/type pins remain fixed and every residual advisory has an explicit disposition before accepting local upgrade completion. Audit is zero; evidence and remaining platform/release limitations are recorded in security-remediation.md.

Use independent focused review of auth/status/ownership/draft/race/rollout paths and run container audits. Named `/code-review` and `/security-review` were not callable during intake; their status remains unavailable unless actually discovered and executed. Do not substitute source inspection for a behavioral pass.
