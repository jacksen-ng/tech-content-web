---
name: tcw-db
description: Relational-database domain context for tech-content-web. Load ONLY when DB/persistence work is actually requested. v1 uses NO database — all persistence is files in Cloud Storage and in-memory sessions. This skill holds the Cloud SQL connection pattern to use IF and WHEN relational state is reintroduced.
---

# tcw-db

> **Snapshot — verify before trusting.** This skill is mostly a future-reference pattern; v1 has no DB. Per harness-engineering Phase 3.5, confirm the current persistence shape in the live code before acting.
> **Ground-truth anchors:** current persistence `backend/chat/session_store.py` (in-memory sessions) · config `backend/core/config.py` · GCS access `backend/core/gcs.py`. No `cloud-sql` / connector code should exist yet — `Grep` to confirm before assuming a DB layer is present.

## Status: not in use in v1
There is **no database** in v1. Persistence is:
- Raw scrapes, knowledge reports, search cache → **Cloud Storage** files (see tcw-data-knowledge / tcw-cloud-infra).
- Conversation history → **in-memory** (`backend/chat/session_store.py`, 30-min TTL, 10-turn cap).

Do not introduce a database to "clean things up." Cloud SQL is reintroduced only if conversation history persistence, user accounts, or other relational state become genuine requirements. If a task implies that need, surface it as a scope decision first (it touches CLAUDE.md §11-class decisions and the "no auth / no DB in v1" north star).

## Cloud SQL connection pattern (reference for reintroduction)
When (and only when) Cloud SQL comes back:
- Connect via the **Cloud SQL Python Connector** (`cloud-sql-python-connector`) or a Unix socket from Cloud Run — never public IP with hardcoded credentials.
- **Connection pooling matters more, not less**, because Cloud Run spins up many instances against a hard connection ceiling. Reuse the `QueuePool(size=10, overflow=20)` pattern; tune `size` down if multi-instance pressure shows up.
- Prefer **IAM auth** over password auth where the connector supports it — fewer secrets to rotate.
- Lazy-init the pool at module load is fine, but keep heavy connection setup out of the request hot path (cold-start sensitivity — see tcw-cloud-infra).

## When auth lands
The in-memory session store gains a `user_id → list[session_id]` index **without changing the wire protocol**. Plan the migration so the SSE envelope and `ChatRequest` shape stay stable.

## Conventions
snake_case, 4-space, f-strings, no inline comments. Any schema migration / destructive DB op requires explicit per-action user approval through the harness-engineering Phase-7 gate.
