# Implementation — Better Auth migration

- **Status:** approved on 2026-09-16; slices 1–5 locally implemented in part and verified as recorded in `testresults.md`; production/recovery/retirement incomplete.
- **Proposed branch:** `codex/better-auth-migration`; no branch operation authorized.
- **Goal:** active in the current Codex task; no token budget imposed.

## Slice 1 — Isolated library and transport proof

Use Node 22 containers and isolated PostgreSQL. Pin `better-auth@1.7.5`, `pg@8.23.0` and development types `@types/pg@8.23.1`. Registry metadata was checked on 2026-09-16: repositories are respectively better-auth/better-auth, brianc/node-postgres and DefinitelyTyped/DefinitelyTyped; all report MIT. Better Auth peers include Next 16 and React 19; pg requires Node >=16. These checks establish provenance, not absence of vulnerabilities.

Prefer built-in fetch for Resend and Upstash REST, avoiding unnecessary SDKs. Generate schema through supported APIs of the pinned package if available; otherwise propose a verified, pinned official CLI before executing it. Review generated schema and exact lockfile. Preserve the prior dependency audit separately from introduced advisories. Do not run lifecycle scripts unnecessarily or install on the host.

Prove supported `auth.api` calls, Cookie forwarding, hashed verification, fixed sessions, atomic consumption, JWT ES256 configuration, sanitized output and a known imported UUID before general app edits. No private adapter patching. If the version cannot meet the boundary, report the precise blocker before changing architecture.

## Slice 2 — Server authentication and facades

Add server-only, lazy auth/config/pg/mail modules. Avoid requiring production secrets at static build time. Keep a small connection pool and explicitly validate SSL/connection configuration for Neon. Fail closed when runtime configuration is missing.

Expose only:

- `POST /api/auth/magic-link/request`
- `POST /api/auth/magic-link/verify`
- `GET /api/auth/session`
- `POST /api/auth/logout`
- `GET /api/auth/jwks`
- `POST /api/chat/stream`

Do not mount a generic library catch-all. Enforce exact trusted origin, JSON and an app action header on browser POSTs. Never pass arbitrary client headers through. Sanitize verify/session bodies and disable JWT response headers; preserve all legitimate Set-Cookie values. Personalized responses and fetches are no-store. Public JWKS receives a separate bounded cache policy.

Use only Magic Link and JWT plugins. Fifteen-minute hashed verification tokens; fixed seven-day sessions with refresh and cookie-cache disabled; ES256 application JWT with fixed issuer, backend audience, stable subject and approximately sixty-second expiry. Check server-only account status before session issuance and each generation admission. Never permit clients to write status/import fields.

Mail callback builds the canonical fragment confirmation link from the library token and uses Resend with tracking disabled. Distinguish delivery acceptance from inbox delivery. Add shared atomic limits in a separate Redis namespace: sixty-second email cooldown, five/email/hour, twenty/trusted-IP/hour, global daily ceiling min(200, configured provider budget). Hash limiter identifiers; never trust arbitrary forwarded IP headers. Define a conservative fallback when the platform cannot supply a verified IP. Outages refuse sends. Network retries must use provider-supported idempotency; ambiguous failures cannot trigger unbounded new sends.

## Slice 3 — Backend identity, ownership and stream bridge

Update `backend/api/auth.py`, `backend/core/config.py`, `backend/api/routes/chat.py` and `backend/chat/session_store.py`. Preserve PyJWT and the current spending limiter. Introduce independent authentication mode and admission-pause controls for preparation/cutover.

New mode requires bridge authentication plus a strictly validated JWT: signature, ES256, issuer, audience, expiry, nonempty stable subject and bounded lifetime. Map malformed credentials to 401 and trusted JWKS/config outages to 503. Reject browser spoofed identity. Bound unknown-key refresh amplification and verify rotation behavior.

Conversation records include `owner_user_id` under `chat:v2:`. Authorize existing records before loading message content into generation, refreshing TTL or counting admission. Reject foreign IDs as 404. Missing/expired records receive a fresh server-generated ID; never reuse a caller-supplied unknown ID. Do not read or claim old ownerless records. Redis ownership uncertainty fails closed instead of creating a session that might overwrite another user. Guard writes with the expected owner and validate stored schema.

Create keys with collision protection and make owner-conditional saves atomic, covering both `Session.append` and the route's final save. Keep the existing whole-document history concurrency limitation explicit; this migration does not silently promise multi-writer history merging. Order admission as bridge/JWT, maintenance, owner check, spending counter, then provider work; avoid constructing costly agent dependencies for rejected requests.

Next.js checks real session/status per request, obtains the server JWT and forwards only the expected JSON contract to the fixed backend URL with reconstructed trusted headers. Relay SSE incrementally, propagate failures and cancellation; never expose internal auth headers. Preserve current guided-writing events and AI settings.

The local server bridge uses `http://backend:8000` inside Compose, distinct from the browser's existing public API URL `http://localhost:8000`. Production uses the configured backend origin. Never derive this destination from a request header.

## Slice 4 — Client integration and local-data preservation

Replace Supabase session consumers with one sanitized app session contract. Switch only chat transport to same-origin; public library fetching remains unchanged. Implement `design.md`, account-scoped new storage, explicit legacy import/export and focus/tab revalidation. Add AbortController and a request/account epoch so stale events cannot modify a newly selected account. Initial unauthenticated navigation may redirect; expiry/outage in a mounted editor must preserve text and save/copy access.

Keep legacy code available during preparation, isolated behind an explicit mode. Do not silently introduce indefinite dual-issuer acceptance. Retire old SDK/files/settings only at the scoped cleanup checkpoint; historical spec 038 remains historical documentation.

## Slice 5 — Data migration and infrastructure

Add reviewed versioned schema and import tooling: dry-run default, explicit apply, minimal encrypted off-repository input, stable UUIDs, no password/token imports, quarantine normalization conflicts, preserve inactive/pending status, repeatability and row reconciliation. New identities need no fabricated password account rows. Source export access is temporary and never an application runtime dependency.

Add local isolated DB/test-mail setup and server environment examples; keep secret values out of source. Production uses Neon + Resend. Sender setup: add `auth.jacksen-ng.com` in Resend, copy the exact supplied DKIM and SPF/return-path MX records into the currently authoritative Spaceship DNS, verify them, then configure sender and a reviewed DMARC policy. Do not replace nameservers, root MX or existing TXT records. No guessed provider-specific DNS values.

Next.js server owns AUTH_DATABASE_URL, BETTER_AUTH_SECRET, BETTER_AUTH_URL, RESEND_API_KEY, AUTH_MAIL_FROM, AUTH_BRIDGE_SECRET and auth limiter configuration. Backend owns fixed issuer/audience/JWKS URL, bridge secret, auth mode/pause, existing AI keys and generation Redis. Use separate preview/test credentials and databases. Never prefix secrets with NEXT_PUBLIC_. Keep Vercel zero-config backend routing.

## Slice 6 — Rehearsal, release and retirement

Run `testing.md`, record evidence in `testresults.md`, and review resulting changes. Named code-review/security-review tools are currently unavailable: report that gap explicitly and perform focused review; never label unavailable gates passed.

Before cutover: reconcile source inventory, verify real sender and inbox, prove Vercel two-hop SSE and prepare an ownership-safe rollback release. Pause new admissions and auth issuance, drain streams, freeze source identity changes or reconcile a bounded final delta, import and match deployments. Validate identity and spending controls while paused, then resume. Public pages remain open.

Observe delivery/login/401/503/stream/fuse failures. Proposed standby is seven days; it is not an automatic deadline or authorization to delete. At a separately authorized cleanup checkpoint, remove active Supabase dependency/configuration and test a final build without Supabase access. Preserve recovery artifacts under a defined retention policy.

## Authorized work after set approval

The dependency maintenance in [security-remediation.md](security-remediation.md) was separately approved on 2026-09-16. It preserves the approved auth architecture and user experience; no new UI design is proposed. Follow its registry/provenance and isolated-validation sequence. The user explicitly requires waiting for their confirmation before commit or push.

Implementation edits, isolated migrations, focused tests, container lint/build and documentation updates within this spec. Dependency installation approval names the three packages above and their reviewed lockfile dependencies. External production writes, sending test mail, paid resources, Git operations and deletions require their applicable existing or subsequent scope; do not infer any from a local test pass.

## Deviation log

User approved the five-document set and named dependencies on 2026-09-16. These refinements preserve the approved intent:

- Better Auth's supported `signOut` API can swallow database errors. The facade verifies persistent revocation before reporting success or forwarding clearing Cookies; fault injection covers read and delete failures.
- The frozen workspace owner is sent as an expectation header, compared to the real Cookie session before forwarding. It never serves as an identity credential. Legacy mode checks the exact SDK session supplying the bearer.
- Imported record hashes include monotonic source snapshot watermarks, including unchanged rows; stale exports cannot reactivate newer disabled records.
- Source export uses the approved `pg` dependency with a read-only, repeatable-read query over minimal Supabase fields. It encrypts in memory, refuses file overwrite, and carries missing prior identities as deletion tombstones. Real source access remains pending.
- The pinned package exposes supported schema generation and server APIs; no extra CLI/Resend/Neon SDK was installed. Tests use Node 22 type stripping and explicit TypeScript extensions in server-only imports.
- The confirmation always displays the account-switch/save warning regardless of session hydration timing. The recovery banner saves successfully before reloading.
- Local mail, backend SSE and Upstash HTTP fixtures are explicitly isolated. Their results do not satisfy live delivery, platform or recovery criteria.
- Persisted chat records require all mandatory v2 fields and a valid owner shape; corrupt input fails unavailable without replacing its stored bytes.
- Preserve the existing daily generation-limit message across the bridge; a backend daily-cap 429 must not acquire the authentication limiter's 60-second retry instruction. Forward no arbitrary upstream error text or headers.
- A storage-independent recovery core now captures minimal identity/import state and transactionally reconciles an isolated restore, with freshness/mapping guards and expiration of restored credentials. A local database-copy proof passes; independent persistent journal selection/integration and actual Neon recovery are still pending.
- Supplemented browser cancellation checks with a deterministic client-race unit harness executing the actual transpiled hook and SSE parser. Non-aborting streams deliver stale data while a new request is active; guard-removal negative controls prove observable contamination. This adds no dependency or production code and does not replace actual React/browser/storage acceptance.

Remaining work includes independent latest-status/revocation journaling, a restricted ownership-safe legacy rollback mechanism, actual Neon restore and operational rollback rehearsals. Selecting legacy `AUTH_MODE` alone is not a complete rollback procedure. External configuration, final source reconciliation, release, observation and cleanup remain unexecuted.

### R2 journal implementation detail — selected 2026-09-16

The user selected an independently encrypted prefix in the existing R2 bucket. Reuse the backend's existing boto3 dependency through a bounded, separately authenticated internal object endpoint; the frontend sends only authenticated ciphertext. No new SDK is needed. Separate encryption and transport secrets from the login secret. No object deletion or automatic retention policy is authorized.

Serialize identity mutations with a transaction-scoped advisory lock (compatible with pooled PostgreSQL); publish an immutable encrypted intent before mutation and its bound complete minimal identity snapshot before returning login cookies. Conditional object creation prevents concurrent cloned databases from overwriting the same revision. Reject gaps, incomplete intents, foreign origins, authentication failures and current-directory mismatch. Recovery obtains freshness from the independently read journal, not an arbitrary operator timestamp. A failed publication leaves a visible unresolved operation; only a deliberate reconciliation against the still-authoritative live database may complete it.

Capture imported mappings, restrictions, tombstones and post-backup new identities. Restores invalidate all sessions and links, so individual session tokens are never journaled. Read-only session admission must also refuse a directory that differs from the current complete journal. Bootstrap only while admissions are paused; ordinary runtime never silently initializes an empty journal. The restricted Supabase rollback and real Neon restore remain separate unfinished steps.

Grounding: [R2 consistency](https://developers.cloudflare.com/r2/reference/consistency/) and [S3 compatibility](https://developers.cloudflare.com/r2/api/s3/api/). Direct S3 access avoids cached custom-domain reads; immutable conditional writes avoid last-writer-wins replacement.
