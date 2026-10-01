# Requirement — Production auth cutover to self-hosted Better Auth

- **Status:** implemented (closed 2026-10-01)
- **Spec:** 043-production-auth-cutover
- **Date:** 2026-09-16
- **Basis:** [spec 042](../042-better-auth-migration/requirement.md) shipped the code in Supabase-preparation mode. This spec performs the production activation only.

## Problem / why now

Spec 042 deployed the complete Better Auth implementation to production but deliberately left
`AUTH_MODE` unset, so both Vercel projects fall back to the code default `supabase`. Live probes
confirm this: `GET /api/auth/session` returns `{"mode":"supabase"}` and `GET /api/auth/jwks`
returns 503. The user has decided to activate the self-hosted login now, directly on production,
without a staging environment. The blast radius is one to two accounts, all owned by the user.

## In scope

- Adding the remaining Better Auth runtime settings to both Vercel production environments.
- Initializing the production recovery journal, which is a hard runtime dependency.
- Flipping `AUTH_MODE` to `better-auth` on both projects as a matched pair and redeploying.
- Smoke-verifying the real login, generation and logout paths on production.
- A documented, rehearsed-on-paper rollback to Supabase mode.

## Out of scope

- Identity import from Supabase. The user re-registers with the same address and accepts a new UUID.
- Deleting or retiring the Supabase project. It stays as the rollback target; deletion is a separate
  decision requiring its own per-action approval.
- Removing the Supabase dependency, `frontend/lib/supabase.ts`, the legacy verifier or any dead code.
- The unresolved journal repair path (intent published, cursor advance failed). The user accepted it
  as deferred risk; it does not execute in normal operation.
- Any change to the application origin. It stays `https://tech-content-frontend.vercel.app`.
- Staging or preview environments of any kind.

## Impact map

- **Frontend/UX:** No code change. `AUTH_MODE` already switches [login/page.tsx:14](../../../frontend/app/login/page.tsx),
  [auth/callback/page.tsx:8](../../../frontend/app/auth/callback/page.tsx) and
  [api/auth/session/route.ts:8](../../../frontend/app/api/auth/session/route.ts) between the two
  designed flows. The user-visible delta is covered in `design.md`.
- **Backend/API:** No code change. [auth.py:102](../../../backend/api/auth.py) dispatches on
  `AUTH_MODE`. The journal transport route at `/internal/auth-journal` is already mounted and is
  independent of `AUTH_MODE`; it needs `AUTH_JOURNAL_TRANSPORT_SECRET`, `AUTH_JWT_ISSUER` and
  `AUTH_JOURNAL_ENVIRONMENT` to leave its 503 state. The 5-agent loop, tool gating and the grounding
  gate are untouched. No quality number is rendered, so the never-invent-numbers red line is not engaged.
- **Data/DB:** Neon `tech-content-auth` already has the three migrations applied and zero users. This
  spec writes the journal cursor row and creates immutable R2 objects under
  `auth-recovery/v1/production/<sha256(origin)>/`. The corpus bucket is shared but the prefix is
  separate. Upstash is reused; the auth limiter uses its own key namespace and the existing global
  generation fuse keys are untouched.
- **Cross-cutting:** No new dependency. Sign-in stays scoped to `/workspace`; `/`, `/research`,
  `/slide` and `/library` remain open, preserving the CLAUDE.md §3 decision. Every existing session
  is invalidated, so the user must sign in again. Blast radius and rollback are in `fallback.md`.

## Acceptance criteria

1. Both Vercel production projects carry every required setting, and neither carries a value that
   violates the mutual-distinctness rule enforced by `journal-config.mjs`.
2. With `AUTH_MODE` still absent, both projects redeploy successfully and production behavior is
   unchanged: session reports `supabase` and the public pages stay reachable.
3. The production journal reports initialized, at revision 1, with no pending operation.
4. After the matched flip, `GET /api/auth/session` reports `better-auth` and `GET /api/auth/jwks`
   returns a JWKS document containing at least one ES256 key.
5. A real magic-link email is delivered to the user's inbox from `login@auth.jacksen-ng.com`, and its
   link completes sign-in through the explicit confirmation step.
6. An authenticated generation request streams incrementally: the first token arrives measurably
   before the response completes, proving the two-hop SSE path is not buffered.
7. Logout revokes the session, and the public pages remain reachable throughout.
8. Rollback is proven available: reverting `AUTH_MODE` on both projects and redeploying restores the
   Supabase login without any code change.

## Delegated decisions

- Application origin stays `https://tech-content-frontend.vercel.app`. The user chose this over
  provisioning a custom domain first, accepting that a later domain move invalidates cookies and
  outstanding links.
- Upstash is reused rather than provisioned separately.
- Identity import is skipped. The user accepts losing the old UUID, the few hours of `chat:v2:`
  records created since the last release, and any `tech_content_drafts_v2` entries saved under the
  old UUID. Per-user counters are unaffected because `RATE_LIMIT_DAILY_PER_USER` is 0.
- No staging. The user accepts that the flip is itself the first real execution of the new path.
- The journal repair gap stays deferred rather than blocking the cutover.

## Open questions

None.
