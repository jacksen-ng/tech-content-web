# Implementation — Supabase authentication + global spend fuse

- **Proposed branch:** `feat/038-supabase-auth` <!-- creating it is a git action, approved per-action at Phase 8 -->

Slices are ordered so the **security boundary lands first**. Slice 1 alone already stops the
budget leak (it 401s everything, including our own frontend); slice 3 restores the frontend.
That ordering is deliberate — if the work is interrupted, the failure mode is "the demo is
locked" rather than "the keys are open".

## Slices

### Slice 0 — Probe Supabase against the real project (no app code) — **DONE 2026-08-12**

Per **L-015**: verify the platform's actual behavior with the smallest possible probe before
building on it. Results are recorded in `requirement.md` → Probe results.

- [x] JWKS endpoint → HTTP 200, one `EC` / `ES256` signing key. Asymmetric verification confirmed.
- [x] Auth settings → `email` enabled, `disable_signup: false`, `mailer_autoconfirm: false`.
- [~] Real-token `aud` deferred: it cannot be observed before a sign-in exists. Neutralized by
  making the audience check opt-in (see below) rather than by guessing the value.
- [~] Callback shape resolved by decision rather than observation: this repo pins the client to
  implicit flow, so `/auth/callback` relies on `detectSessionInUrl` and does not call
  `exchangeCodeForSession`.

Touched surfaces: none (throwaway commands + the Supabase dashboard). Skill: **tcw-cloud-infra**.

### Slice 1 — Backend auth gate

- `backend/core/config.py` — add `SUPABASE_PROJECT_URL: str = ""`, `SUPABASE_JWT_AUDIENCE: str =
  ""`, `RATE_LIMIT_DAILY_PER_USER: int = 0`, `RATE_LIMIT_DAILY_GLOBAL: int = 300`.
- `backend/api/auth.py` (new) — module docstring, no inline comments:
  - a process-level JWKS cache keyed by `kid`, refreshed on a cache miss and at most once per
    N seconds, so key rotation self-heals without a redeploy and a bogus `kid` cannot become a
    fetch amplifier;
  - `AuthenticatedUser` dataclass (`user_id`, `email`);
  - `require_user(authorization: str | None = Header(default=None)) -> AuthenticatedUser`,
    raising `HTTPException(401, "ログインが必要です。")` on a missing/malformed bearer, a
    signature failure, an expired token, or an issuer mismatch;
  - verification is `ES256`-capable via `pyjwt[crypto]`; `verify_signature`, `verify_exp` and
    `verify_iss` are all on, with `iss` pinned to `f"{settings.SUPABASE_PROJECT_URL}/auth/v1"`.
    `aud` is verified **only when `SUPABASE_JWT_AUDIENCE` is non-empty**; the first successful
    verification logs which claims were present (names only, no values) so the operator can
    switch the audience check on from evidence.
  - Exception handling is **narrow and re-raising**: catch `jwt.PyJWTError` subclasses
    explicitly. Per **L-014**, no broad `except Exception` sits over this path — a bug in key
    fetching must surface, not silently degrade into a 401 that looks like a bad password.
- `backend/api/routes/chat.py` — add `user: AuthenticatedUser = Depends(require_user)`. The
  route body is otherwise untouched.
- `backend/requirements.txt` — add `pyjwt[crypto]>=2.10`.

Touched surfaces: `backend/api`, `backend/core`. Skill: **tcw-backend**.

### Slice 2 — Rate limiting (global fuse + dormant per-user counter)

- `backend/core/rate_limit.py` (new) — mirrors the Upstash idiom in `chat/session_store.py`
  (REST client, no pool), but **fails closed**:
  - `check_and_increment(user_id) -> None`, raising `HTTPException(429, <JP message>)` when a
    cap is exceeded and `HTTPException(503, <JP message>)` when Redis is unreachable;
  - keys `ratelimit:global:{YYYY-MM-DD}` and `ratelimit:user:{sub}:{YYYY-MM-DD}` on the **UTC**
    day, each `INCR` followed by `EXPIRE` ~48h so no reaper is needed;
  - the per-user cap is evaluated only when `RATE_LIMIT_DAILY_PER_USER > 0`; the counter is
    incremented either way so turning the cap on later has same-day history;
  - a tripped fuse logs at ERROR (the operator must see it in Vercel logs); a 401/429 logs the
    user id and a **masked** token tail only — never the token, never a key.
- `backend/api/routes/chat.py` — call the check after `require_user`, before the agent runs.

Touched surfaces: `backend/core`, `backend/api`. Skills: **tcw-backend**, **tcw-cloud-infra**.

### Slice 3 — Frontend auth

- `frontend/package.json` — add `@supabase/supabase-js` (installing is a **privileged action**;
  it waits for its own approval at Phase 8, and the install itself runs in the container per §5).
- `frontend/lib/supabase.ts` (new) — the browser client from
  `NEXT_PUBLIC_SUPABASE_URL` + `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, pinned to
  `flowType: 'implicit'` with `detectSessionInUrl: true` (see the flow-type decision in
  `requirement.md`).
- `frontend/hooks/useSupabaseSession.ts` (new) — `{ session, isLoaded, signOut }`, subscribing to
  `onAuthStateChange` and unsubscribing on unmount; mirrors the `useUserProfile` shape.
- `frontend/app/login/page.tsx` + `frontend/components/auth/LoginForm.tsx` (new) — per
  `design.md`, including the L-012 guard on both the button and the submit handler.
- `frontend/app/auth/callback/page.tsx` (new) — completes the session, then `router.replace`s to
  the `redirect` param (validated to be a same-origin **relative path starting with `/`** so the
  parameter cannot be used as an open redirect).
- `frontend/components/shell/AppShell.tsx` — add `/login` and `/auth/callback` to the
  chrome-bypass list.
- `frontend/components/shell/Navbar.tsx` — conditional logout button.
- `frontend/app/workspace/page.tsx` — the gate: while `!isLoaded` render the checking state;
  with no session `router.replace('/login?redirect=/workspace')`.
- `frontend/lib/api.ts` — `chat()` reads the current access token and sets
  `Authorization: Bearer …`. The `/library` helpers are left unauthenticated.

Touched surfaces: `frontend/**`. Skill: **tcw-frontend**.

### Slice 4 — Environment, docs, and skill sync

- Env vars into **both** Vercel projects and both local files (**L-007**):
  - `tech-content-frontend` + `frontend/.env.local`: `NEXT_PUBLIC_SUPABASE_URL`,
    `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` (the operator already stores the same two values in
    the root `.env` under un-prefixed names; the frontend needs its own prefixed copies because
    Next.js only exposes `NEXT_PUBLIC_*` to the browser)
  - `tech-content-backend` + root `.env`: `SUPABASE_PROJECT_URL` (already present),
    `SUPABASE_JWT_AUDIENCE`, `RATE_LIMIT_DAILY_PER_USER`, `RATE_LIMIT_DAILY_GLOBAL`
  - `.env.example` updated with the names (never values).
- `CLAUDE.md` §3 — amend "No signup walls" to scope it to the public pages, and note in §8's
  settled list that auth is Supabase magic-link with open signup and a global daily fuse.
- Skill sync: `tcw-backend` (the new auth dependency on `/chat/stream`), `tcw-cloud-infra`
  (Supabase env vars, fail-closed posture), `tcw-frontend` (the `/login` route and the gate).
- `frontend/.env.local.example` gains the two public names.

Touched surfaces: repo config + docs. Skill: **tcw-cloud-infra**.

## Authorized Tier-2 actions

Creating and editing the source files listed above; editing `requirements.txt` and
`package.json` manifests; editing `CLAUDE.md`, `.env.example`, `frontend/.env.local.example`,
and the three skill files; writing this spec's `testresults.md`; running containerized builds,
lints, and the probe commands in slice 0.

**Not authorized here** (each needs its own approval when reached): installing the two packages,
creating the branch, any commit, any push, and writing real secret values into `.env` /
`frontend/.env.local` or the Vercel dashboards — those last ones are the operator's to enter.

## Deviation log

<!-- appended during Phase 5 — mechanics-only deviations that keep the approved intent -->

- **2026-08-12, slice 3 — the frontend's Supabase env reaches the container as a build arg, not
  a `.env.local` file.** Same intent (the browser bundle must carry the two public values),
  different mechanics. `NEXT_PUBLIC_*` is inlined by Next.js at **build** time, and
  `frontend/Dockerfile` builds in a separate stage that never reads `frontend/.env.local`, so
  the originally-planned file would have had no effect on the Docker path — the running app
  would have seen `undefined`. Added `ARG`/`ENV` pairs to the builder stage ahead of
  `npm run build`, and wired `docker-compose.yml` to interpolate them from the root `.env`
  (`${SUPABASE_PROJECT_URL}` / `${SUPABASE_PUBLISHABLE_KEY}`), which reuses the names the
  operator already set and keeps the values out of git. `frontend/.env.local` remains relevant
  only to a host `next dev`, which this project does not use.
- **2026-08-12, slice 1 — JWKS handling uses PyJWT's own `PyJWKClient` rather than a
  hand-rolled cache.** Same intent (cached keys, bounded refetch on unknown `kid`), less custom
  code to get wrong. Verified against the live source that `cache_jwk_set` and `lifespan` are
  real parameters and that `PyJWKClientConnectionError` subclasses `PyJWTError`, which is what
  lets the connection failure be split off to 503 before the generic 401 handler.
- **2026-08-12, slice 1 — the first-verification log records the `aud` value, not just claim
  names.** `requirement.md` said values masked; `aud` is the one datum the operator needs in
  order to switch `SUPABASE_JWT_AUDIENCE` on, and it is a fixed role string rather than a
  secret. All other claims are still logged by name only.
