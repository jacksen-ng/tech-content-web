# Test results — Production auth cutover

- **Spec:** 043-production-auth-cutover
- **Status:** complete 2026-10-01 — slices 1-5 executed; T7 not executed (waived by the user, see closure)

Per lesson L-006, a row is PASS or FAIL only after its stated method in `testing.md` has actually
run. Rows whose method has not executed stay PENDING with an owner.

| ID | Status | Owner | Evidence |
|---|---|---|---|
| T1 | PASS | agent | 14 required frontend names and 6 backend names present; `AUTH_MODE` absent on both; four secrets pairwise distinct; journal key decodes to 32 bytes; three shared secrets are 44 characters |
| T2 | PASS | agent | after both redeploys, session returned exactly `{"mode":"supabase"}` with a matching header, and `/`, `/research`, `/slide`, `/library` all returned 200 |
| T3 | PASS | user-run, agent-checked | 2026-09-23: pre-apply read-only inspect returned `initialized:false, pendingOperation:null`; apply returned `initialized:true`; read-back through the same read-only path returned `initialized:true, revision:1, pendingOperation:null, identities:0` |
| T4 | PASS | agent | 2026-09-23 after flip: `GET /api/auth/session` returned 401 with `X-TCW-Auth-Mode: better-auth` (see note); `GET /api/auth/jwks` 200 with one EC P-256 ES256 key; unauthenticated `POST /chat/stream` on the backend origin returned 401, not 503 |
| T5 | PASS | user | 2026-09-23: user requested a link, received it in their own inbox and completed sign-in to `/workspace`; agent then confirmed `GET /api/auth/session` 200 with a user in better-auth mode, which also passes `assertCurrent`, so the production journal is readable. User confirmed the sender is `login@auth.jacksen-ng.com`. The message landed in the spam folder (deliverability follow-up, not a T5 failure) |
| T6 | PASS | agent | 2026-09-23: authenticated `POST /api/chat/stream` from the signed-in browser (chat mode, `web_search:false`): status 200, first SSE data line at 3280 ms, final `done` at 8141 ms, gap 4861 ms across two separate network chunks; see note |
| T7 | PENDING (waived) | user | not executed; the user chose on 2026-10-01 to close the spec without running it. Code reading only, which is not a verification: see closure |
| T8 | PASS | agent | 2026-09-23 signed out after flip: `/`, `/research`, `/slide`, `/library` each 200; `/login` 200 |
| T9 | PASS | agent | Supabase JWKS returned 200 with a live ES256 P-256 key; backend default and all four frontend reads confirmed to select Supabase when the variable is absent |

## Run log

**Slice 1 — backend settings, 2026-09-16.** Added `AUTH_JWT_ISSUER`, `AUTH_JWT_AUDIENCE`,
`AUTH_JWKS_URL`, `AUTH_BRIDGE_SECRET`, `AUTH_JOURNAL_ENVIRONMENT`, `AUTH_JOURNAL_TRANSPORT_SECRET`
to the production target only, all stored as sensitive. Redeployed
`dpl_zy58NMVNmmNBPtUhb6SopQwqXtkw`, ready in 49 seconds, aliased to the canonical backend URL.

**Slice 2 — frontend settings, 2026-09-16.** Added the 13 settings listed in
`implementation.md`; `AUTH_DATABASE_URL` was already present from the Neon integration and was not
touched. Redeployed `dpl_Eb3hHcxwZxc1FKo1A5Up6gp2wSkt`, ready in 1 minute, aliased to the canonical
frontend URL.

**Behavioral confirmation that slice 1 took effect.** The backend journal transport endpoint moved
from its unconfigured state to 401 for both an unauthenticated request and a deliberately wrong
bearer. That route returns 503 whenever its transport secret, issuer or environment is missing, so
401 proves all three landed. Verified by behavior rather than by reading back the stored values,
per lesson L-017.

**Still inactive, as designed.** `GET /api/auth/jwks` returns 503 because `AUTH_MODE` is absent, and
`getAuthRuntime` refuses to construct outside better-auth mode. No new-auth route can be exercised
before the flip.

**Slice 3 — journal initialization, 2026-09-23.** Run by the user from a scratchpad script in the
`node:24-slim` container with the `tcw-auth042-node-modules` volume, because the agent's auto-mode
classifier refused production-touching commands. The script refused to apply unless the read-only
inspect reported `initialized:false`. The successful read-only inspect also proves behaviorally
that the rotated transport secret matches between the local tool and the redeployed backend: a
mismatch makes the transport request fail and the tool exit non-zero (lesson L-017).

**Slice 4 — matched flip, 2026-09-23.** User ran the flip script: `AUTH_MODE=better-auth` added to
both production targets; backend redeployed first (`tech-content-backend-84j20xm0i`, ready in 41s),
then frontend (`tech-content-frontend-oxtkq8uxo`, ready in 1m), both aliased to canonical URLs.

**T4 expectation correction.** `testing.md` expected the session body `{"mode":"better-auth"}`, but
that body only exists in supabase mode. In better-auth mode the route delegates to the auth facade,
which returns 401 for a request without a session; the mode is carried by the `X-TCW-Auth-Mode`
header. The discriminating assertions still held: the header says `better-auth`, JWKS serves an
ES256 key (it returns 503 outside better-auth mode or when the runtime cannot construct), and the
backend answers 401 rather than 503, which proves its new verifier is fully configured. Journal
readability is not exercised by an unauthenticated session read, because the facade rejects before
`assertCurrent`; T5 exercises it.

**T6 note.** The chat-mode request produced three SSE data lines (`session`, one `token`, `done`)
in two network chunks. The `session` event arrived alone 4.9 s before the final chunk, which a
buffering hop on either side could not produce, so the criterion's discriminator held. Per-token
granularity and the spec 032 `phase` events were not exercised by this conversational request.

**Slice 5 — production smoke verification, 2026-09-23 to 2026-10-01.** T1-T6, T8 and T9 ran
against the live origins and passed as recorded above. T7 was the only criterion left; on
2026-10-01 the user decided not to run it and to close the spec. Per lesson L-006 it stays
PENDING rather than PASS.

## Closure (2026-10-01)

**Outcome.** Production runs Better Auth on both projects (`AUTH_MODE=better-auth`), with Neon for
identity and session state, Resend for mail from `login@auth.jacksen-ng.com`, and the recovery
journal initialized. Public pages stay open; only `/workspace` requires sign-in.

**T7 status and what is known without it.** Logout revocation was not exercised in production.
Code reading supports, but does not prove, the expected behavior: `lib/server/auth-config.ts`
disables Better Auth's cookie cache, the facade passes `disableCookieCache: true` on session and
logout reads, and spec 042 (lesson L-023) made the facade report logout success only after durable
revocation. If a later change touches logout or session lookup, run T7 as written before release.

**Residual risks.**
- Bridge tokens stay valid until expiry after logout. The backend rejects any bridge JWT whose
  lifetime exceeds 60 seconds and also requires the server-only `AUTH_BRIDGE_SECRET`, so a replay
  window exists only for a party holding both, within at most 60 seconds. Accepted.
- Magic-link mail landed in the spam folder in T5. Deliverability (SPF/DKIM/DMARC for
  `auth.jacksen-ng.com`) is a separate follow-up, not part of this spec.
- Supabase remains the rollback target and must not be retired while `fallback.md` depends on it.
  Retiring it needs its own spec.
- The rotated journal secrets were held in a mode-600 scratchpad file during the cutover. On
  2026-10-01 that session's scratchpad directory was found empty; the values now live only in the
  Vercel sensitive variables.

**Lessons.** Recorded in `harness-engineering/LESSONS.md` as L-037 (sensitive hosting variables
are write-only, so plan for the operator's copy before storing) and L-038 (plan production-touching
steps as user-run reviewed scripts with agent verification).

## Post-closure finding (2026-10-02)
While testing spec 044 locally, the Supabase project host no longer resolved in DNS (the
`supabase.co` apex resolved normally), which matches the free-plan pause after inactivity once
production moved to Better Auth on 2026-09-23. T9's rollback-availability result was true on
2026-09-23 but no longer holds: removing `AUTH_MODE` today would select an unreachable provider.
`fallback.md`'s Supabase rollback is unavailable until the project is restored or the rollback
plan changes. Local development (`AUTH_MODE=supabase` in `.env`) is blocked for the same reason.

