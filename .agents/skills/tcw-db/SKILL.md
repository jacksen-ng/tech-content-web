---
name: tcw-db
description: Relational-database domain context for tech-content-web. Load when DB/persistence work is requested. Spec 042 introduces approved Better Auth identity/session persistence in Neon PostgreSQL; corpus and chat history remain in R2 and Redis. Production cutover completed on 2026-09-23 (spec 043).
---

# tcw-db

> **Snapshot — verify before trusting.** Production runs Better Auth on Neon since 2026-09-23 (spec 043); spec 042's recovery and Supabase-retirement items remain open. Confirm runtime mode and the spec's evidence before operating on any database.
> **Ground-truth anchors:** `frontend/lib/server/auth-config.ts`, `auth-runtime.ts`, `frontend/auth/migrations/`, `frontend/auth-tools/`, `docs/specs/042-better-auth-migration/operations.md`, `backend/chat/session_store.py`, `backend/core/config.py`.

## Status: identity database live in production
Persistence is:
- Authentication users, fixed seven-day sessions, hashed magic-link verifications and signing keys → Better Auth via pinned `pg`, targeting a dedicated Neon database. Local proof uses isolated PostgreSQL; the production Neon database and recovery journal were initialized in spec 043 (spec 043 ran no Supabase identity import; legacy users sign in again).
- Raw scrapes, knowledge reports, the cron heartbeat → **Cloudflare R2** objects via `backend/core/object_store.py` (see tcw-data-knowledge / tcw-cloud-infra).
- Conversation history → **Upstash Redis** (`backend/chat/session_store.py`, REST client, JSON per session, sliding 30-min TTL, native `EXPIRE`, no reaper). This replaced the original in-memory store in spec 035; sessions now survive across serverless instances.

Do not move corpus or chat persistence into PostgreSQL as part of this auth migration. Chat records use owner-checked `chat:v2:` Redis keys; old ownerless keys remain unread.

## Engine decision
The user selected **Neon PostgreSQL + Resend + Better Auth** in spec 042. Do not reopen that choice without cause. Production credentials are held as Vercel environment variables, never in the repo. Existing Neon resources belonging to other projects are out of scope. GCP/Cloud SQL remains retired.

## Connection rules that survive the platform change
These held for Cloud SQL and hold for any managed Postgres reached from serverless:
- **Never public IP with hardcoded credentials.** Use the provider's connector/pooler and credentials injected as environment variables.
- **Connection pooling matters more, not less**, because serverless spins up many instances against a hard connection ceiling. Prefer the provider's server-side pooler (e.g. PgBouncer-style) over a large in-process pool; a per-instance `QueuePool(size=10, overflow=20)` multiplied by instance count exhausts the ceiling fast.
- Prefer **IAM / token auth** over static passwords where the provider supports it — fewer secrets to rotate.
- Keep heavy connection setup out of the request hot path (cold-start sensitivity — see tcw-cloud-infra).

## Migration invariants
Preserve Supabase UUIDs and status through encrypted minimal inventory; mandatory relogin, no session/password import. Versioned schema and import default to dry-run. Reject normalization conflicts, modified target records and stale source snapshots. SSE and `ChatRequest` stay stable. An independent current status journal plus restored-session/link invalidation is required before recovery; the current importer is not a restore/rollback implementation.

## Conventions
snake_case, 4-space, f-strings, no inline comments. Any schema migration / destructive DB op requires explicit per-action user approval through the harness-engineering Phase-7 gate.
