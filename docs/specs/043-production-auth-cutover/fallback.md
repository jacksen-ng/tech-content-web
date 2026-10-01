# Fallback — Production auth cutover

- **Status:** implemented (closed 2026-10-01)
- **Spec:** 043-production-auth-cutover

## Blast radius

`/workspace` and generation. One to two accounts, all the user's own. The public pages `/`,
`/research`, `/slide` and `/library` are served without authentication and are unaffected by every
failure mode below, so the demo north star survives even a total auth outage.

What can break: a missing or mistyped setting refuses every request with 503; a one-sided flip
rejects every request with 401; an uninitialized or unreadable journal blocks session reads, verify
and logout; Resend accepting but not delivering leaves the user unable to obtain a link; either hop
buffering the SSE response degrades generation into a single late dump.

What is not at risk: the corpus in R2 outside the journal prefix, the crawler and its cron, the
global daily generation fuse keys in Upstash, the AI provider configuration, and every public page.

## Detection

Watch `GET /api/auth/session` for its mode and status, `GET /api/auth/jwks` for 200 versus 503, the
backend's 401 versus 503 split on `/chat/stream`, and the time between the first SSE data line and
stream completion. Never log a token, a full email address or a login URL. No alerting automation
is created by this spec.

## Rollback procedure

The code default is `supabase` in both `backend/core/config.py` and the three frontend reads, so
removing the variable is sufficient. No code change, no revert, no Git action.

1. Remove `AUTH_MODE` from the production target of `tech-content-backend`, then redeploy it.
2. Remove `AUTH_MODE` from the production target of `tech-content-frontend`, then redeploy it.
3. Confirm `GET /api/auth/session` reports `supabase` again and the Supabase login page renders.
4. Sign in through Supabase to confirm the path is live.

Expected duration is a few minutes, bounded by two Vercel builds. The frontend and backend may be
ordered either way for rollback, because a Supabase-mode backend rejecting a stale bridge token is
the same 401 the user would already be seeing.

Leave every other setting in place. They are inert while `AUTH_MODE` is absent, and removing them
would only have to be undone before the next attempt.

## What rollback does not undo

Neon rows created by a successful sign-in, the journal revision published in R2, and any Better Auth
session issued before the rollback. None of these interfere with Supabase mode, because that path
reads neither store. A later second attempt resumes from the existing journal head rather than
reinitializing, so do not run `--operation=initialize --apply` twice; `operation` refuses when a head
already exists.

## Known deferred risk

If a journal intent publishes but its database cursor fails to advance, admissions stay closed and
there is no supported repair path. The user accepted this as deferred. It does not execute in normal
operation. If it occurs, the response is to roll back to Supabase mode by the procedure above and
raise the repair as its own spec, not to force the journal forward.

## Retention

The Supabase project stays alive as the rollback target. Retiring it is a separate decision and a
separate per-action approval. Do not delete the project, its keys, the Supabase dependency or the
legacy code as part of this spec.

## Verified

- [ ] Rollback preconditions confirmed (T9).
- [ ] Rollback executed. Only filled if a failure forces it; a clean cutover leaves this unchecked.
