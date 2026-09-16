# Requirement — Better Auth migration

- **Status:** approved by the user on 2026-09-16; implementation in progress.
- **Spec:** 042-better-auth-migration
- **Date:** 2026-09-16
- **Basis:** [researched revision 2](../../self-hosted-magic-link-migration-plan-v2.md).

## Problem / why now

The user has instructed us to replace Supabase Magic Link with application-hosted Better Auth, selected Neon PostgreSQL and Resend, and requested an active goal through migration completion. The existing application delegates login/session ownership to Supabase and accepts its JWTs in FastAPI. This spec turns the researched plan into implementation slices. It does not treat local completion as production cutover.

## In scope

- Better Auth 1.7.5 inside the existing Next.js Node runtime, PostgreSQL via pg, Magic Link and JWT plugins only.
- Neon for production identity/session storage and Resend for delivery; local isolated PostgreSQL and a test mail transport for verification.
- Same-origin HttpOnly browser sessions, explicit link confirmation, fixed seven-day sessions, fifteen-minute single-use hashed verification tokens.
- A sanitized auth facade and streaming Next.js-to-FastAPI bridge, with a short-lived ES256 JWT plus a separate bridge credential.
- Stable imported user UUIDs, account-status checks, conversation ownership, preserved generation counters, and account-scoped local drafts/preferences with explicit legacy import.
- Versioned schema, repeatable import/reconciliation tooling, controlled cutover and rollback runbooks, tests and deployment evidence.
- Sender recommendation: `login@auth.jacksen-ng.com`, using the user's existing domain. Keep the application's current origin stable.

## Out of scope

Passwords, social login, organizations, billing, a new account dashboard, cloud draft sync, AI/provider changes, crawler/research changes and any sibling repository. No bulk email notifications. No paid plan upgrades or unapproved Git/deletion operations.

## Impact map

| Surface | Grounded current behavior | Required change |
|---|---|---|
| `frontend/lib/supabase.ts`, login/callback, session hook, Navbar/workspace | Browser Supabase SDK, implicit callback and browser session | Shared sanitized app-session state; explicit confirmation and persistent server session |
| `frontend/lib/api.ts`, `useChatStream` | Browser bearer request directly to FastAPI; stream lacks account-change cancellation | Same-origin stream bridge, abort/detach stale streams, preserve current draft on expiry/outage |
| Next.js server | No local authentication service | Lazy server-only configuration, pg pool, mail transport, auth facade, JWKS and bridge |
| `backend/api/auth.py`, config | Supabase public JWKS; audience may be disabled | Strict application issuer/audience/ES256/expiry/subject plus constant-time bridge check |
| `backend/api/routes/chat.py`, session store | Counter admission precedes session load; supplied IDs lack ownership | Authorize owner before counting; server-generated IDs, `chat:v2:` records, no legacy auto-claim |
| Existing Redis fuse | Global UTC daily cap; stable user-ID counters | Retain keys and fail-closed behavior; separate distributed auth admission namespace |
| Browser persistence | Shared `tech_content_drafts_v1` / `user_profile_v1` keys | Preserve legacy bytes, explicit import/export, new account-scoped writes |
| Identity data | Supabase UUID is the authenticated subject | Minimal authorized export, preserve UUID and account status; everyone reauthenticates |
| Docker/Vercel/env/docs | Separate frontend/backend deployments; Supabase build settings | Server secrets, local DB fixture, matched deployments and context updates |

Public pages remain open; only `/workspace` and generation require authentication. Open signup and the existing global spending fuse remain unchanged. No fabricated research/quality metrics.

## Acceptance criteria

1. New login, session lookup, generation and logout work with Supabase network access blocked.
2. Browser responses/storage never expose session credentials, internal JWTs or the bridge secret; only the protected Cookie holds the browser credential.
3. Link GET/HEAD cannot consume tokens; explicit POST verification is single-use under concurrent requests, fixed to `/workspace` and robust against scanners.
4. Fresh session/status checks govern every generation admission; invalid/missing auth is 401 and auth infrastructure failure is 503 without clearing a valid local draft.
5. Both bridge authentication and a valid short-lived JWT are necessary. The existing generation fuse still fails closed.
6. User A cannot read/write/refresh user B's conversation, including supplied or old ownerless IDs; rejected ownership requests do not spend generation allowance.
7. Imported UUID/status continuity, collision quarantine, repeat import and final source reconciliation are demonstrated before production resume.
8. Legacy drafts remain intact and unassigned until explicit import; account switching cannot attach late stream output to another account.
9. Real delivery, Vercel incremental SSE, deployment isolation, restore and rollback are verified before declaring production migration complete.

## Decisions and authorization record

- User chose Better Auth and instructed implementation of revision 2 and creation of a goal.
- User explicitly selected Neon + Resend.
- User owns `jacksen-ng.com`; DNS inspection returned `launch1.spaceship.net` and `launch2.spaceship.net`. No DNS changes have been made.
- This set carries forward revision 2 defaults: fixed seven-day session, explicit confirmation, stable IDs, mandatory relogin and seven-day optional rollback standby. Standby is a proposed operational checkpoint, not an automatically scheduled action.
- User approved this five-document set, installation of the named packages and reviewed dependencies, and the sender subdomain on 2026-09-16. User also authorized read-only local CLI account checks. Git actions, deletion, paid provisioning and production cutover remain outside this approval.
- On 2026-09-16 the user additionally authorized restoring only the existing Supabase project `tech-content-web` (`alkvxizakcnyacgjaxof`) for subsequent read-only migration checks, without payment or user modifications. This does not authorize a replacement project, upgrade, source-user edits, production cutover or deletion.

## Remaining deployment prerequisites

Conditional addition awaiting separate approval: [security-remediation.md](security-remediation.md) proposes resolving the pre-existing dependency advisories through a same-major framework upgrade and compatible transitive patches. It does not change authentication design or authorize release; the original auth dependency pins remain fixed.

Neon/Resend account access and plan/region limits; verified sender DNS records from Resend; server secrets entered through hosting/local secret storage; authorized Supabase inventory access and current source state; an authorized test inbox; a maintenance window and scoped release operations. These gate external provisioning/cutover, not the isolated proof once this set is approved. Do not infer empty production accounts from lack of access.

Cloud preparation authorization, 2026-09-16: after confirming browser logins, the user explicitly approved the free Resend domain `auth.jacksen-ng.com` in Tokyo and only its generated DKIM, SPF and return-path MX records, with tracking disabled, all 13 existing DNS records preserved, and no real email. The previously approved same-project Supabase restoration and this sender configuration have now been completed and verified; evidence is in `cloud-readiness.md`. This authorization does not cover paid upgrades, new API credentials, real mail, Neon provisioning, Git publication or production cutover.
