---
name: tcw-db
description: Relational-database domain context for tech-content-web. Load ONLY when DB/persistence work is actually requested. Authentication identity and sessions live in Neon PostgreSQL via Better Auth (specs 042/043, production since 2026-09-23); the corpus stays in Cloudflare R2 and chat sessions in Upstash Redis. Records that shape and the connection rules for managed Postgres from serverless.
---

# tcw-db

## Spec 042 update (2026-09-16)

The earlier no-database/open-engine guidance below is superseded for authentication by the user's approved Better Auth + Neon PostgreSQL + Resend migration. Production switched to Better Auth on 2026-09-23 (spec 043); Supabase remains only as the rollback target selected by removing `AUTH_MODE`. Use `.agents/skills/tcw-db/SKILL.md` and `docs/specs/042-better-auth-migration/operations.md` for current schema/import/environment details. Corpus stays in R2 and chat stays owner-checked in Redis. Independent status journaling and recovery/rollback rehearsals remain incomplete; do not infer readiness from local tests or reuse another project's Neon database.

> **Snapshot — verify before trusting.** The only relational database is the Better Auth identity store in Neon; everything else is R2 or Redis. Per harness-engineering Phase 3.5, confirm the current persistence shape in the live code before acting.
> **Ground-truth anchors:** current persistence `backend/chat/session_store.py` (Upstash Redis) · config `backend/core/config.py` · object storage `backend/core/object_store.py`. Auth SQL lives under `frontend/lib/server/auth-*.ts`, `frontend/auth/migrations/` and `frontend/auth-tools/`; the backend has no SQL layer — `Grep` to confirm before assuming otherwise.

## Status: no relational DB in v1
Persistence is:
- Raw scrapes, knowledge reports, the cron heartbeat → **Cloudflare R2** objects via `backend/core/object_store.py` (see tcw-data-knowledge / tcw-cloud-infra).
- Conversation history → **Upstash Redis** (`backend/chat/session_store.py`, REST client, JSON per session, sliding 30-min TTL, native `EXPIRE`, no reaper). This replaced the original in-memory store in spec 035; sessions now survive across serverless instances.

Do not introduce a relational database to "clean things up." One is reintroduced only if user accounts or other genuinely relational state become requirements. If a task implies that need, surface it as a scope decision first (it touches the "no auth / no DB in v1" north star).

## Choosing the engine — OPEN, do not decide unilaterally
The previous version of this skill prescribed **Cloud SQL** with the Cloud SQL Python Connector. That is obsolete: GCP was decommissioned in spec 035 and the projects deleted (spec 036). There is no successor decision on record.

If relational state is ever needed, propose 2–3 options with tradeoffs and WAIT — the natural candidates given the current stack are the Vercel Marketplace storage integrations (e.g. Neon Postgres) or a separately managed Postgres, but nothing here is settled. Treat picking one as Tier 1.

## Connection rules that survive the platform change
These held for Cloud SQL and hold for any managed Postgres reached from serverless:
- **Never public IP with hardcoded credentials.** Use the provider's connector/pooler and credentials injected as environment variables.
- **Connection pooling matters more, not less**, because serverless spins up many instances against a hard connection ceiling. Prefer the provider's server-side pooler (e.g. PgBouncer-style) over a large in-process pool; a per-instance `QueuePool(size=10, overflow=20)` multiplied by instance count exhausts the ceiling fast.
- Prefer **IAM / token auth** over static passwords where the provider supports it — fewer secrets to rotate.
- Keep heavy connection setup out of the request hot path (cold-start sensitivity — see tcw-cloud-infra).

## When auth lands
The session store gains a `user_id → list[session_id]` index **without changing the wire protocol**. Plan the migration so the SSE envelope and `ChatRequest` shape stay stable.

## Conventions
snake_case, 4-space, f-strings, no inline comments. Any schema migration / destructive DB op requires explicit per-action user approval through the harness-engineering Phase-7 gate.
