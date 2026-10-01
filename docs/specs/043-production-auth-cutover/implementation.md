# Implementation — Production auth cutover

- **Status:** implemented (closed 2026-10-01)
- **Spec:** 043-production-auth-cutover
- **Branch:** none proposed. This spec changes no application source, so no commit is required for
  the cutover itself. Only the spec documents are new files; committing them is a separate Git
  action needing its own approval.

## Grounded platform rule

Vercel's documentation states that environment variable changes are not applied to previous
deployments and only apply to new deployments, and that each new deployment picks up the latest
variable values. The documented rotation procedure is edit, save, then redeploy. Therefore every
settings change below is inert until that project is redeployed, and `vercel redeploy` is
sufficient. No Git push is required to activate any change in this spec.

Source: [Vercel environment variables](https://vercel.com/docs/environment-variables) and
[rotating environment variables](https://vercel.com/docs/environment-variables/rotating-secrets).

## Ordering constraints discovered during grounding

1. The journal transport endpoint lives on the backend and is gated only by
   `AUTH_JOURNAL_TRANSPORT_SECRET`, `AUTH_JWT_ISSUER` and `AUTH_JOURNAL_ENVIRONMENT`. It is
   independent of `AUTH_MODE`, so the backend can serve journal writes while still in Supabase mode.
   The backend must therefore be configured and redeployed before the journal can be initialized.
2. `createRecoveryJournal.assertCurrent` throws when the journal head has no state, and the auth
   facade calls it on session reads, on verify and on logout. An uninitialized journal means no
   login at all, so initialization must precede the flip.
3. No new-auth route can be exercised before the flip. `getAuthRuntime` throws a 503 whenever
   `AUTH_MODE` is not `better-auth`, so slices 1 and 2 cannot be smoke-tested beyond confirming that
   production behavior is unchanged.
4. `AUTH_MODE` must flip on both projects together. A one-sided flip means the frontend presents an
   ES256 bridge token to a backend still verifying against Supabase's JWKS, which rejects every
   request.
5. `journal-config.mjs` refuses to construct when `AUTH_JOURNAL_KEY`, `AUTH_JOURNAL_TRANSPORT_SECRET`
   and `BETTER_AUTH_SECRET` are not mutually distinct, and requires the journal key to decode to
   exactly 32 bytes.

## Slice 1 — Backend production settings

Add to `tech-content-backend`, production target only. `AUTH_MODE` is deliberately omitted.

| Setting | Value |
|---|---|
| `AUTH_JWT_ISSUER` | `https://tech-content-frontend.vercel.app` |
| `AUTH_JWT_AUDIENCE` | `tech-content-backend` |
| `AUTH_JWKS_URL` | `https://tech-content-frontend.vercel.app/api/auth/jwks` |
| `AUTH_BRIDGE_SECRET` | generated, shared with the frontend |
| `AUTH_JOURNAL_ENVIRONMENT` | `production` |
| `AUTH_JOURNAL_TRANSPORT_SECRET` | generated, shared with the frontend |

Then redeploy the backend's current production deployment. Existing R2 credentials already satisfy
the journal route's object access; no storage setting changes.

## Slice 2 — Frontend production settings

Add to `tech-content-frontend`, production target only. `AUTH_MODE` is deliberately omitted.
`AUTH_DATABASE_URL` already exists from the Neon integration and is not touched.

| Setting | Value |
|---|---|
| `BETTER_AUTH_URL` | `https://tech-content-frontend.vercel.app` |
| `BETTER_AUTH_SECRET` | generated |
| `AUTH_JWT_AUDIENCE` | `tech-content-backend` |
| `AUTH_BACKEND_URL` | `https://tech-content-backend.vercel.app` |
| `AUTH_BRIDGE_SECRET` | same value as the backend |
| `AUTH_JOURNAL_ENVIRONMENT` | `production` |
| `AUTH_JOURNAL_KEY` | generated, 32 bytes base64 |
| `AUTH_JOURNAL_TRANSPORT_SECRET` | same value as the backend |
| `AUTH_REDIS_REST_URL` | the existing Upstash REST URL |
| `AUTH_REDIS_REST_TOKEN` | the existing Upstash REST token |
| `AUTH_MAIL_FROM` | `login@auth.jacksen-ng.com` |
| `AUTH_MAIL_DAILY_LIMIT` | `100` |
| `RESEND_API_KEY` | the user's Resend key |

Then redeploy the frontend's current production deployment.

## Slice 3 — Production journal initialization

This slice writes to Neon and to R2 and is a database operation. It pauses for the user's explicit
confirmation before executing.

Run `auth-tools/journal-admin.mjs` in a Node 24 container with the frontend dependency volume, using
an untracked mounted environment file. Inspect first, then apply:

```sh
node auth-tools/journal-admin.mjs --operation=initialize
node auth-tools/journal-admin.mjs --operation=initialize --apply
```

The apply path requires `AUTH_ADMISSIONS_PAUSED=true` and `AUTH_JOURNAL_MAINTENANCE=true` in the
tool's own environment. It connects with `AUTH_DATABASE_URL` set to the Neon direct connection and
reaches R2 through `AUTH_BACKEND_URL` pointed at the production backend, authenticated with the
transport secret from slice 1.

## Slice 4 — Matched flip

Set `AUTH_MODE=better-auth` on both production targets, then redeploy both. Redeploy the backend
first so that it can already accept bridge tokens when the frontend starts minting them; a backend
that flips late rejects requests, while a backend that flips early simply has no new-mode traffic yet.

## Slice 5 — Production smoke verification

Execute `testing.md` against the live origin. This is the first real execution of the new path, so
failures here are expected to be diagnosed against `fallback.md` rather than patched in place.

## Tier-1 pauses this spec contains

- Slice 3 is a database operation and waits for explicit confirmation.
- Committing these spec documents is a Git action and waits for explicit approval.
- No delete operation is proposed. Supabase retirement is out of scope.

## Deviation log

Entries are appended here during Phase 5 if mechanics change while intent holds.

- **2026-09-23, slice 3 — journal secrets rotated.** The slice 1-2 secrets were stored as Vercel
  sensitive variables, so `vercel env pull` returns only a placeholder and the journal tool could
  not obtain `AUTH_JOURNAL_KEY` or `AUTH_JOURNAL_TRANSPORT_SECRET`. With user approval, both were
  regenerated locally (32 random bytes, base64) and overwritten with `vercel env update` on the
  frontend, and the transport secret on the backend, then the backend was redeployed. Safe because
  the journal was uninitialized and no Better Auth session existed. `BETTER_AUTH_SECRET` and
  `AUTH_BRIDGE_SECRET` were not touched. The new values live only in an untracked, mode-600
  scratchpad file for the duration of the cutover.
- **2026-09-23, slices 3-4 — user-executed production commands.** The agent's auto-mode classifier
  refuses secret-store writes, production redeploys and production-backed tool runs. Those steps
  were executed by the user from reviewed scratchpad scripts; the agent performed all verification.
