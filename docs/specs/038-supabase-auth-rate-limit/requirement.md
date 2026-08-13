# Requirement — Supabase authentication + global spend fuse

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 038-supabase-auth-rate-limit

## Problem / why now

`POST /chat/stream` is publicly reachable at the backend's Vercel URL and spends the
operator's own OpenAI and Anthropic API keys on every call. Anyone who learns the frontend
URL — or simply the backend URL — can burn that budget without limit. The CORS allow-list in
`api/main.py` does not help: CORS constrains browsers, not `curl`.

Gating only the frontend would repeat **L-012** (a lock that guards one interaction path and
leaves the others live). The real boundary must sit in FastAPI: every request to the expensive
endpoint carries a Supabase-issued JWT, verified against Supabase's public JWKS, and every
accepted request is counted against a global daily fuse that caps total spend.

## Authentication model — why magic link needs no separate confirmation step

Worth stating explicitly, because the password-based mental model does not carry over and the
difference decides how the frontend is built.

With email + password, **sign up**, **confirm email**, and **sign in** are three distinct
actions. Confirmation has to be bolted on because a password proves nothing about the mailbox:
anyone can type someone else's address and choose a password for it.

With magic link there is only one action. The sole way to obtain a session is to open a
one-time signed link delivered to the address, and doing so *is* the proof of mailbox control.
So sign-up, confirmation, and sign-in collapse into the same gesture:

1. The visitor submits an address. On an address Supabase has never seen, a row is created in
   `auth.users` with `email_confirmed_at` unset (visible in the dashboard as awaiting
   verification), and a one-time token is emailed. On a known address, no new user is created —
   only a fresh link.
2. Opening the link validates the token (single use, ~1 hour expiry, signed), sets
   `email_confirmed_at`, and issues the access token.
3. Every subsequent sign-in is byte-identical from the user's point of view.

Two consequences this spec depends on:

- **There is no "registered but unconfirmed" state that can hold a session.** No extra
  confirmation gate is designed or built. The probe confirmed `mailer_autoconfirm: false`,
  which is what preserves this property — were it true, Supabase would mark users confirmed
  without the click and the security premise would collapse.
- **Every account costs one reachable inbox.** That is the friction that makes sock-puppet
  accounts non-free under the open-signup decision. It does not defeat disposable-mail
  services, which is precisely why the global daily fuse — not the account model — is what
  actually bounds spend.

The open-vs-invite lever is a single client option, `signInWithOtp({ options: {
shouldCreateUser } })`: `true` (this spec) creates accounts for unknown addresses; `false`
rejects them so only operator-created users can sign in. Switching later is a one-line change
with no schema or backend consequence.

## In scope

- Supabase Auth with **email magic link**, open self-service signup.
- Backend JWT verification on `POST /chat/stream` via the project's public JWKS endpoint
  (`{SUPABASE_PROJECT_URL}/auth/v1/.well-known/jwks.json`), with an in-process key cache.
- A **global daily request fuse** in Upstash Redis: once the whole site exceeds
  `RATE_LIMIT_DAILY_GLOBAL` accepted `/chat/stream` requests in a UTC day, further requests
  are rejected with 429 until the next UTC day.
- A **per-user daily counter** written on the same path, enforced only when
  `RATE_LIMIT_DAILY_PER_USER > 0`. Default `0` = unlimited per user (operator's current
  intent; the counter exists so enabling it later is an env change, not a code change).
- Frontend: a `/login` magic-link page, a `/auth/callback` handler, session persistence,
  `Authorization: Bearer <access_token>` on the `/chat/stream` fetch, a client-side gate on
  `/workspace`, and a logout affordance.
- Amend `CLAUDE.md` §3, which currently states "No signup walls" — that rule is now scoped to
  the public pages.

## Out of scope

- Gating `/`, `/research`, `/slide`, `/library`. They cost no LLM spend and carry the thesis
  narrative; keeping them open preserves the 30-second north star. Decided by the user.
- `/health` stays open (liveness probe). `/cron/crawl` keeps its existing `CRON_SECRET`
  bearer check — untouched by this spec.
- Roles, permissions, per-user profiles in Postgres. Supabase's built-in `auth.users` is the
  only user store; **no relational schema is introduced** and `tcw-db` stays deferred.
- Password login, OAuth providers, email allow-listing. Signup stays open by decision.
- Token-metered quota (counting real token usage). Rejected as disproportionate for v1.
- `proxy.ts` server-side route gating. The client-side gate is UX only; the security boundary
  is the backend. Revisit only if the login flash becomes a demo problem.
- Custom SMTP for auth emails. Flagged as a launch risk below, not built here.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:**
  - *Placement & entry* — new `/login` route (outside `AppShell` chrome, like `/` and
    `/research`); new `/auth/callback` route; `/workspace` gains a gate that redirects
    unauthenticated visitors to `/login`.
  - *Component strategy* — build a small `LoginForm`; reuse existing Tailwind theme tokens and
    the button/input idioms already in `components/ui/`. Logout goes in the existing shell nav.
  - *State management* — Supabase's browser client persists the session in `localStorage` and
    refreshes it; a `useSupabaseSession` hook mirrors the existing `useUserProfile` idiom.
  - *States* — login: default / submitting / sent / error / email-throttled. Workspace gate:
    checking (spinner) / authenticated (render) / unauthenticated (redirect).
  - *Copy* — Japanese, no emoji, lucide-react icons only (see `design.md`).
  - *Ripple* — `lib/api.ts::chat()` gains an auth header; `AppShell` gains auth state. The
    `/library` fetches stay unauthenticated and unchanged.
- **Backend/API:**
  - *New surface* — `api/auth.py` (JWKS cache + `require_user` dependency),
    `core/rate_limit.py` (Upstash counters). No new routes.
  - *Existing-API impact* — `POST /chat/stream` becomes authenticated. This is a **breaking
    contract change** for any existing client; the only client is this repo's frontend, updated
    in the same spec. The SSE event envelope is unchanged, so `lib/types.ts` needs no edit.
  - *Business rules* — reject with 401 when the bearer is missing, malformed, expired, or fails
    signature/audience checks; 429 when the global fuse is blown (or the per-user cap when
    enabled); 503 when the counter store is unreachable (**fail closed**, user's decision).
  - *Agent-loop & provider impact* — none. The gate sits in front of the route handler; the
    5-agent loop, tool gating, and the grounding gate are untouched.
  - *Quality-number red line* — not engaged. No numeric quality claim is added. Counter values
    are runtime signals, and per **L-011** any count shown in the UI must come from a real
    response value, never a hardcoded one; this spec renders no counter in the UI at all.
  - *Errors & idempotency* — the fuse increments **before** the stream starts, so a request that
    later crashes still counts. Accepted: it fails safe toward the budget.
- **Data/DB:** No relational schema. Two Upstash key families with native TTL:
  `ratelimit:global:{YYYY-MM-DD}` and `ratelimit:user:{sub}:{YYYY-MM-DD}`, both `EXPIRE` ~48h.
  No change to the R2 raw layout, the locked sources, or the crawl cadence.
- **Cross-cutting:**
  - *Dependencies* — one new backend package (`pyjwt[crypto]`), one new frontend package
    (`@supabase/supabase-js`). All verified against the live registries (see below).
  - *Domain scope* — infrastructure; the AI-coding / vibe-coding / harness-engineering vertical
    is unchanged.
  - *Security* — the trust boundary moves to the JWT signature. No Supabase secret key is used
    anywhere; verification needs only public JWKS. Never log a full token — mask to last 4 per
    the `/security-review` rule.
  - *Observability* — log auth rejections at WARNING with the reason and a masked token tail;
    log every fuse trip at ERROR so a blown cap is visible in Vercel logs.
  - *Rollout* — env vars must land in **both** Vercel projects before the code deploys, or the
    backend 500s on every chat request (**L-007**, adapted from the old workflow split to the
    two-project Vercel layout).
  - *Blast radius* — a bug here takes the workspace offline entirely. See `fallback.md`.

## Probe results (slice 0, run 2026-08-12 against the live project)

Recorded here because slices 1–4 are written against these facts rather than against
assumptions (**L-015**).

| Probe | Result | Consequence |
|---|---|---|
| JWKS endpoint | HTTP 200, 1 key, `kty: EC`, `alg: ES256`, `use: sig` | Asymmetric signing is already active. No legacy-HS256 migration needed; verification uses the public key only, so **no Supabase secret enters this repo**. |
| Auth settings | `email` provider enabled, `disable_signup: false`, `mailer_autoconfirm: false` | Magic link and open signup are live as chosen; email confirmation is enforced by the flow itself. |
| Real-token claims (`aud`/`iss`) | **Not yet observed** — requires a completed sign-in, which requires the frontend | De-risked by design instead of by assumption: see the audience decision below. |
| Callback delivery shape | Determined by the client's `flowType`, which this repo sets | See the flow-type decision below. |

## Dependency provenance (verified 2026-08-12, live registries)

| Package | Latest | Registry evidence | Verdict |
|---|---|---|---|
| `@supabase/supabase-js` | 2.112.3 | `github.com/supabase/supabase-js`, MIT, 815 versions since 2020-01-17, published 2026-08-11 | official |
| `PyJWT` (`pyjwt[crypto]`) | 2.13.0 | `github.com/jpadilla/pyjwt`, 55 releases, `crypto` extra pulls `cryptography>=3.4.0` | official |

`@supabase/ssr` was verified too (`github.com/supabase/ssr`, MIT, 0.12.4) but is **not adopted** —
see Delegated decisions.

## Acceptance criteria

1. An unauthenticated `curl -X POST` to the deployed `/chat/stream` returns **401**, and no LLM
   provider call is made.
2. A request bearing a syntactically valid but **wrongly signed** JWT returns 401.
3. A request bearing a valid Supabase access token streams normally, with the SSE envelope
   byte-identical in shape to today's.
4. `/health`, `/library/*`, `/`, `/research`, `/slide` remain reachable with no credential.
5. Visiting `/workspace` while signed out lands on `/login`; completing the magic-link flow
   returns the user to `/workspace` in a working, streaming state.
6. With `RATE_LIMIT_DAILY_GLOBAL` set to a small test value, the (N+1)th accepted request
   returns 429 and the response body carries the Japanese user-facing message.
7. With `RATE_LIMIT_DAILY_PER_USER=0`, a single user can exceed that test value freely while the
   global fuse still trips — proving per-user is off and global is on.
8. With the Upstash credentials made invalid, `/chat/stream` returns **503**, not 200 —
   the counter store failing must not silently disable the fuse.
9. No full token or Supabase key appears in any log line at any level.

## Delegated decisions

- **Only `/workspace` requires login** — user chose this over locking the whole site, so the
  public thesis pages keep the 30-second north star. Consequence: `CLAUDE.md` §3 is amended
  rather than deleted.
- **Per-user quota unlimited for now, global fuse on** — user stated per-user requests are
  "暂时无上限". Recommendation taken: build the per-user counter anyway and ship it disabled
  via `RATE_LIMIT_DAILY_PER_USER=0`, so enabling it later costs one env var.
- **Fail closed when Upstash is unreachable** — user's explicit choice. This deliberately
  differs from `chat/session_store.py`, which fails open (degrading to per-request sessions).
  Rationale: losing history is cosmetic; losing the spend fuse defeats the entire spec.
- **Drop `@supabase/ssr`** (recommendation, low stakes): with a client-side gate there is no
  server-side session to hydrate, so the cookie-adapter package earns nothing. One fewer
  dependency. Reversible if `proxy.ts` gating is ever adopted.
- **`RATE_LIMIT_DAILY_GLOBAL` default `300`** — an operator-set placeholder, **not** a figure
  derived from measured provider cost. The operator sets the real number against their budget;
  deriving it from live pricing is offered as separate follow-up work.
- **Env var naming follows the operator's existing `.env`** — `SUPABASE_PROJECT_URL` (not
  `SUPABASE_URL`) on the backend, since the value is already stored under that name. The
  frontend copies must still be prefixed `NEXT_PUBLIC_*`: without that prefix Next.js does not
  emit the value into the browser bundle, so this is a framework constraint, not a style choice.
- **Signature + expiry + issuer are verified strictly; audience is verified only when
  `SUPABASE_JWT_AUDIENCE` is non-empty** (recommendation, taken). The probe could not observe a
  real token's `aud` without a completed sign-in, and hardcoding the wrong value would 401 every
  legitimate user. `iss` is deterministic (`{SUPABASE_PROJECT_URL}/auth/v1`) and is checked
  strictly; `aud` is defense-in-depth that matters when one JWKS signs for several audiences,
  which is not this project's shape. The first successful verification logs the observed claim
  names (values masked), after which the audience check is switched on via env.
- **Implicit flow rather than PKCE for the magic link** (recommendation, taken — the security
  tradeoff is real and stated here so it can be reversed at the gate). PKCE stores a code
  verifier in the browser that *started* the sign-in, so a link requested on one device and
  opened in another browser — a phone requesting the link, then opening it inside a mail app's
  in-app browser — fails to complete. Implicit flow carries the token in the URL fragment and
  works across browsers. Cost: the access token briefly appears in the URL; `/auth/callback`
  therefore `router.replace`s immediately so it does not persist in history. Given the demo's
  north star and that the app holds no data more sensitive than article drafts, cross-device
  reliability outweighs the fragment exposure. Reversible by one client option if the operator
  prefers PKCE.

## Launch risk (not a blocker, must be known before the demo)

Supabase's built-in auth email sender is rate-limited (a few messages per hour on the free
plan). If several seminar members sign in at once during the demo, some will not receive their
link. Mitigation, if the operator wants it: configure custom SMTP in Supabase. Out of scope
here; recorded in `fallback.md`.

Supabase free-plan projects also pause after roughly a week of inactivity. Whether the existing
daily cron should ping the project to keep it warm is raised in `fallback.md` as a follow-up.

## Open questions

None.
