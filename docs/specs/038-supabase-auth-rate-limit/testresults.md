# Test Results — Supabase authentication + global spend fuse

- **Spec:** 038-supabase-auth-rate-limit
- **Run date:** 2026-08-12 (slices 0–2), 2026-08-13 (slice 3 + live sign-in)
- **Result:** 26 criteria passed; **4 NOT VERIFIED, skipped by operator decision** to ship without them (each named below with what is consequently unproven)

Environment: local `docker compose up -d --build backend` (container **recreated**, not merely
rebuilt — L-002), against the live Supabase project and the live Upstash instance.

## Per criterion

| Slice / criterion | Method | Result | Evidence |
|---|---|---|---|
| S0 · JWKS serves keys, algorithm recorded | `curl $SUPABASE_PROJECT_URL/auth/v1/.well-known/jwks.json` | pass | HTTP 200, 1 key, `kty: EC`, `alg: ES256`, `use: sig` — asymmetric, no HS256 migration needed |
| S0 · email provider + signup policy match design | `curl $SUPABASE_PROJECT_URL/auth/v1/settings` | pass | `email` enabled, `disable_signup: false`, `mailer_autoconfirm: false` |
| S0 · real token `aud`/`iss`/`sub` observed | read the first-verification log line after a live sign-in and generation | pass | `aud='authenticated'`; claims present: `aal, amr, app_metadata, aud, email, exp, iat, is_anonymous, iss, phone, role, session_id, sub, user_metadata` — so the `require: ["exp","iss","sub"]` constraint is satisfiable by real tokens |
| S1 · no `Authorization` header → 401 | `curl -X POST /chat/stream` with no header | pass | `HTTP 401`, body `{"detail":"ログインが必要です。"}` |
| S1 · forged token (real `kid`, plausible claims, attacker key) → 401 | minted an ES256 token in-container with a locally generated EC key carrying the project's real `kid`; curled with it | pass | `HTTP 401`; log reason **`InvalidSignatureError`** — the rejection is the signature check, not an incidental claim failure |
| S1 · malformed bearer → 401 | curl with `Bearer not-a-jwt` | pass | `HTTP 401`, log reason `DecodeError` |
| S1 · wrong auth scheme → 401 | curl with `Basic abc123` | pass | `HTTP 401` |
| S1 · expired genuine token → 401 | curl with a real token past expiry | **NOT VERIFIED — skipped by operator decision 2026-08-13** | unreachable locally by construction: without Supabase's private key a test token dies at the signature stage before `exp` is evaluated. `verify_exp: True` and `require: ["exp", ...]` are asserted in code but never executed against an expired genuine token |
| S1 · valid token → SSE stream starts | live generation from the signed-in browser, observed in backend logs | pass | three consecutive `POST /chat/stream → 200 OK`, one session created, zero `token rejected` lines |
| S1 · `/health` + `/library/sources` still 200 uncredentialed | two curls | pass | `HTTP 200` / `HTTP 200` — the dependency is on the one route, not app-wide |
| S1 · with `SUPABASE_JWT_AUDIENCE` **empty**, forged token still 401 | re-ran the forged curl in the shipped default config | pass | `SUPABASE_JWT_AUDIENCE=''`, `HTTP 401` — making `aud` optional did **not** broaden into disabling signature verification |
| S1 · with `SUPABASE_JWT_AUDIENCE` **wrong**, valid token → 401 | recreate with a bad audience, generate from the signed-in browser | **NOT VERIFIED — skipped by operator decision 2026-08-13** | the container was recreated with `SUPABASE_JWT_AUDIENCE='deliberately-wrong-audience'` and the environment was ready, but the generation that would have exercised it was not run; config restored to `''` and the 401/200 gate re-checked afterwards. Consequence: the audience check is unproven, which is why it ships **disabled** — see the deploy note below |
| S2 · global fuse trips at limit+1 | in-container calls to `check_and_increment` with `global=2`, isolated day-key namespace | pass | 200, 200, **429**; detail is `GLOBAL_LIMIT_MESSAGE`; log `global daily fuse tripped: 3 requests against limit 2` |
| S2 · `per_user=0` means disabled, not "zero allowed" | 5 calls from one identity with `per_user=0` | pass | all 5 returned 200 — request 1 was not rejected |
| S2 · dormant per-user cap enforces when switched on | 2 calls with `per_user=1` | pass | 200, **429** with `USER_LIMIT_MESSAGE`, distinct from the global message |
| S2 · **fail closed** when the counter store is unreachable | set an invalid `UPSTASH_REDIS_REST_TOKEN`, reset the client singleton, call | pass | **503**, not 200; log `rate limit store unreachable; failing closed: WRONGPASS …` |
| S2 · end-to-end 429 over HTTP | lower the global cap below the day's existing count, then generate from the signed-in browser | **NOT VERIFIED — skipped by operator decision 2026-08-13** | the limiter's own logic is proven at module level (11 assertions above), so what is unproven is narrower but real: that the route actually calls it on the HTTP path. Mitigating evidence, not proof — the same three live generations that produced the `200 OK`s ran through `check_and_increment` without raising, so the call site is at least reached and non-throwing |
| S2 · no token or key in logs | `grep -c` the token head across container logs | pass | **0** occurrences; only masked tails present (`for bearer ...Euyg`) |
| S3 · frontend builds in the container | `docker compose up -d --build frontend` | pass | image built and container **recreated**; Next.js build type-checks, no errors |
| S3 · eslint clean in the files this spec created | containerized `npx eslint app components lib hooks -f json`, findings partitioned by file | pass | 0 findings in the six new files. One real finding (`useSupabaseSession.ts:22`, `react-hooks/set-state-in-effect`) was found and fixed by deriving `isLoaded` from initial state instead of setting it inside the effect |
| S3 · `NEXT_PUBLIC_SUPABASE_*` reach the browser bundle | grep the built `.next/static` chunks inside the container for the project ref and the `sb_publishable` prefix | pass | 1 chunk each — the Dockerfile build-arg wiring works; without it both would have been `undefined` at runtime |
| S3 · signed out, `/workspace` lands on `/login` | browser navigation to `http://localhost:3000/workspace` | pass | redirected to `/login?redirect=/workspace`; login form rendered |
| S3 · `redirect` param cannot send the user off-origin | loaded `/login?redirect=//evil.example.com`, stubbed `fetch` to capture the outbound `/auth/v1/otp` call, submitted the form | pass | captured `redirect_to=http://localhost:3000/auth/callback?redirect=%2Fworkspace` — the protocol-relative value was rejected and replaced by the fallback. Exercised the real submit path; no email was sent |
| S3 · implicit flow is actually in effect | inspect the same captured request body | pass | `code_challenge: null`, `code_challenge_method: null` — PKCE would have populated both, so the flow-type decision took effect rather than merely being written down |
| S3 · open signup is actually in effect | inspect the same captured request body | pass | `create_user: true` |
| S3 · login form is server-rendered (no loading flash) | `curl http://localhost:3000/login`, strip scripts and tags | pass | form copy present in the server HTML; the earlier `読み込み中…` fallback is gone after dropping `useSearchParams` from the form |
| S3 · public routes reachable signed out | `curl -o /dev/null -w '%{http_code}'` for `/`, `/research`, `/slide`, `/library` | pass | all `200` |
| S3 · full magic-link round trip → workspace streams | manual browser sign-in, then a live generation | pass | operator completed sign-in and reported generation working; corroborated in backend logs by the first-verification line and three `200 OK` streams |
| S3 · logout clears the session and re-gates `/workspace` | manual browser step | **NOT VERIFIED — skipped by operator decision 2026-08-13** | low risk (`signOut()` is Supabase's own call and the gate is already proven to redirect when no session exists), but not executed |
| S4 · `CLAUDE.md` §3 no longer states an unqualified "No signup walls" | `grep -rn "No signup walls" --include="*.md" .` | pass | zero hits in `CLAUDE.md` and `AGENTS.md`; the only remaining occurrences are inside this spec's own docs, where they quote the old rule as the thing being amended. Both files also gained the sign-in scope in §3, a `spec 038` entry in §8's settled decisions, and an auth sentence in §1. The two files are deliberately **not** identical mirrors (different skill paths, routing rows, and detail level), so each was edited surgically rather than copied |
| S4 · new files visible to git | `git status --short` | pass | `?? backend/api/auth.py`, `?? backend/core/rate_limit.py`, `?? frontend/lib/supabase.ts`, `?? frontend/hooks/useSupabaseSession.ts`, `?? frontend/app/login/`, `?? frontend/app/auth/`, `?? frontend/components/auth/` — none swallowed by an ignore pattern (L-005) |
| S4 · the new dependency introduces no new advisories | ran `npm audit --json` in a container against the **pre-change** manifest from `git show HEAD:` and against the post-change manifest, then compared | pass | identical on both sides: `{low: 1, high: 6, total: 7}`, same seven packages. See residual risk below |

Counter tests ran against isolated `TEST-<uuid>` day-key namespaces, so the live global counter
for the real current day was never incremented. Those keys carry the module's normal 48h TTL and
expire on their own.

## Production verification (2026-08-13, after the first deploy of this spec)

Deployed by pushing two commits to `main`; both Vercel projects built from the Git integration.
The frontend went Ready first, which is the safe ordering — a frontend that sends an auth header
to a backend that ignores it still works, whereas the reverse breaks every request.

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| **AC-1** unauthenticated POST to production `/chat/stream` → 401 | `curl -X POST https://tech-content-backend.vercel.app/chat/stream` | pass | `401` with `{"detail":"ログインが必要です。"}` |
| Env var actually landed in Vercel | the 401-vs-503 discriminator built into `require_user` | pass | a missing `SUPABASE_PROJECT_URL` returns **503** by construction, so the observed **401** proves the variable is set — which mattered because Vercel masks stored values and they cannot be read back |
| forged token vs **production** | minted an ES256 token with the project's real `kid` signed by a throwaway key, curled production | pass | `401` |
| garbage bearer vs production | curl with `Bearer not-a-jwt` | pass | `401` |
| public routes stay open in production | curl `/health`, `/library/sources` on the backend; `/`, `/research`, `/slide`, `/library`, `/login` on the frontend | pass | all `200` |
| production `/workspace` gate | browser navigation | pass | redirected to `/login?redirect=/workspace` |
| production bundle carries the Supabase config | intercepted the real outbound request from the deployed login form | pass | `https://<ref>.supabase.co/auth/v1/otp?redirect_to=https%3A%2F%2Ftech-content-frontend.vercel.app%2Fauth%2Fcallback...` — correct project **and** correct production callback |
| first-deploy build logs read for warnings (L-015) | `vercel inspect --logs` on both deployments | pass | no warning or error lines in either; backend build 7s, deploy completed cleanly |

**Still to confirm with a real production sign-in:** that `https://tech-content-frontend.vercel.app/auth/callback`
is present in the Supabase Redirect URLs allow-list. The interception test stubbed Supabase's
response, so it proves what the app *requests*, not what Supabase *accepts*. If the production
URL was never added, the first real sign-in will bounce to the Site URL instead of the callback.

## Phase 7 — security gate

Reviewed by reading the diff against the categories in `/security-review`, focused on the new
attack surface (JWT verification, the counter path, the redirect parameter, secret handling).

**One real finding, fixed in this spec:**

| Finding | Severity | Status |
|---|---|---|
| `safeRedirect` denied `//evil.com` but not `/\evil.com` — browsers normalise the backslash and treat it as scheme-relative, so the guard could be bypassed for an off-origin redirect after sign-in | Medium | **fixed** — rewritten to allow-list the shape (`/^\/(?![/\\])[^\s]*$/`) instead of denying known-bad prefixes; verified with a 13-case table (protocol-relative, backslash, double backslash, absolute http/https, `javascript:`, whitespace injection, relative, empty, null) — 13/13 |

The earlier browser test passed only because it exercised `//`, the one vector the original
guard did handle. Denying known-bad prefixes fails to the attacker's advantage; allow-listing
the accepted shape fails to the user's.

**Checked and found sound:**

- `algorithms=["ES256","RS256"]` is an explicit allow-list, so the `alg: none` and the
  HS256-signed-with-the-public-key confusion attacks are both closed.
- `require_user` answers **503** when `SUPABASE_PROJECT_URL` is unset rather than falling
  through — a missing configuration cannot silently disable authentication.
- No Supabase secret exists anywhere in the repo; verification uses only the public JWKS.
- No token, key, or email value reaches the logs. `_log_claims_once` records claim **names**
  plus the `aud` role string; rejection paths log a 4-character masked tail. Verified by
  grepping container logs for the token head: 0 occurrences.
- The Redis key is built from the JWT `sub`, which is only reachable after signature
  verification, so the key namespace is not attacker-controlled.
- The publishable key in the browser bundle is by design; the secret key is never referenced.

## Dependency provenance — transitive names the lockfile resolved

`npm ci` refused the first build because `package.json` and `package-lock.json` were out of
sync; regenerating the lockfile (`npm install --package-lock-only`, in a container) pulled in
seven transitive packages. Each was checked against the live registry per §4, including the one
whose name carries no `@supabase/` scope:

| Package | Repository | Verdict |
|---|---|---|
| `@supabase/auth-js`, `functions-js`, `postgrest-js`, `realtime-js`, `storage-js` | `github.com/supabase/supabase-js` | official |
| `@supabase/phoenix` | `github.com/supabase/phoenix` | official |
| `iceberg-js` | `github.com/supabase/iceberg-js` | official — unscoped name, but the repository is the Supabase org, so not a look-alike |

## Residual risk — pre-existing advisories (NOT introduced here)

The before/after audit above proves this spec adds no advisories, but it also surfaces seven
that already existed on `main` and are therefore **not** silently buried:

| Package | Severity | Direct? |
|---|---|---|
| `next` | high | yes |
| `postcss`, `sharp`, `nanoid`, `js-yaml`, `brace-expansion` | high | no |
| `@babel/core` | low | no |

All seven sit in the Next.js build toolchain, none in the Supabase dependency tree. Fixing them
means a Next.js upgrade, which is its own change with its own blast radius — out of scope for an
auth spec and recorded here so it is not lost.

## Deploy note — ship with the audience check OFF

`aud='authenticated'` is now known, so enabling `SUPABASE_JWT_AUDIENCE` is tempting. It ships
**empty** anyway, deliberately: the criterion that would prove the audience check enforces
correctly was skipped, and the exact configuration that is proven working end to end — three
live generations — is the one with the check off. Turning on an unproven check at deploy time
risks 401-ing every real user for a defense-in-depth gain, while signature, expiry and issuer
verification are all already active. Enabling it later is one environment variable plus one
generation to confirm.

## Failures & follow-up

No failures. Three notes on the scope of what was proven:

1. **Four criteria are NOT VERIFIED by operator decision**, not by oversight, and are recorded
   as such rather than as passes (L-006). What each leaves unproven is stated in its row. The
   two with real residual risk are the wrong-audience check and the HTTP-level 429; the deploy
   note above neutralizes the first by shipping the check disabled, and the second is narrowed
   by the module-level assertions plus evidence that the call site is reached.
2. **The expired-token criterion needs re-thinking, not just re-running.** As written it cannot
   fail locally for the reason it intends: a token this repo can mint dies at the signature check
   long before `exp` is read. Same family as L-016 — the method must be able to go red under the
   failure mode it guards, and this one cannot. A workable method would use a genuine token held
   past its ~1h expiry, which is a passive wait rather than a scripted step.
3. **A skipped verification is not a failed one, but it is not a passed one either.** This spec
   can be marked implemented only with these four rows carried forward as known gaps.
