---
name: tcw-db
description: Relational-database domain context for tech-content-web. Load ONLY when DB/persistence work is actually requested. v1 uses NO relational database — persistence is objects in Cloudflare R2 plus Upstash Redis sessions. This skill records that shape and the platform-agnostic connection rules to apply IF and WHEN relational state is reintroduced.
---

# tcw-db

> **Snapshot — verify before trusting.** This skill is mostly a future-reference pattern; v1 has no relational DB. Per harness-engineering Phase 3.5, confirm the current persistence shape in the live code before acting.
> **Ground-truth anchors:** current persistence `backend/chat/session_store.py` (Upstash Redis) · config `backend/core/config.py` · object storage `backend/core/object_store.py`. No SQL / ORM / connector code should exist yet — `Grep` to confirm before assuming a DB layer is present.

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
