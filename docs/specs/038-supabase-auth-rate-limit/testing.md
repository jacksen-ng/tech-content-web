# Testing — Supabase authentication + global spend fuse

Phase 6 runs this file top to bottom. A criterion without a verification method is not a
criterion.

Every method below was written from the **failure mode it must go red on** (**L-016**), not from
the happy path. The named wrong implementation next to each criterion is the one it kills.

Local runs use `docker compose up -d --build backend` and hit `http://localhost:8000` — never a
host Python or Node install (§5, **L-001**). Rebuilding is not enough to observe a change;
the container must be recreated (**L-002**). Any `docker run … python -` heredoc passes `-i`
(**L-003**).

## Slice 0 — Probe  (executed 2026-08-12; results in `requirement.md`)

- [x] The project's JWKS endpoint serves at least one key, and its `alg`/`kty` are recorded —
      verified via `curl -s "$SUPABASE_PROJECT_URL/auth/v1/.well-known/jwks.json"`. Result:
      HTTP 200, one key, `kty: EC`, `alg: ES256`, `use: sig`. *Killed: assuming asymmetric keys
      on a project that only has the legacy HS256 secret, which would make every slice-1
      verification fail at deploy.*
- [x] The email provider and signup policy match the chosen design — verified via
      `curl -s "$SUPABASE_PROJECT_URL/auth/v1/settings"`. Result: `email` enabled,
      `disable_signup: false`, `mailer_autoconfirm: false`. *Killed: building a magic-link flow
      against a project where the email provider is off.*
- [ ] **Deferred, not skipped** — a real access token's `aud`/`iss`/`sub` are recorded from the
      first successful sign-in in slice 3, and the audience check is switched on from that
      evidence. Verify by reading the claim-names log line emitted on first verification, then
      setting `SUPABASE_JWT_AUDIENCE` and re-running the slice-1 valid-token criterion. Owner:
      this spec, at slice 3. *Kills: leaving the audience check permanently off and forgetting
      it was a deliberate deferral rather than a decision.*

## Slice 1 — Backend auth gate

- [ ] No `Authorization` header → **401**, and no provider call happens — verify with
      `curl -s -o /dev/null -w '%{http_code}' -X POST localhost:8000/chat/stream -H 'Content-Type: application/json' -d '{"message":"test"}'`
      then confirm the container logs show no provider request for that call. *Kills: forgetting
      to add the `Depends(require_user)` to the route.*
- [ ] A **forged** token — valid JWT structure, plausible claims, signed with a locally generated
      key that is not Supabase's — → **401** — verify by minting one in a throwaway container
      (`docker run --rm -i …`) and curling with it. *Kills the critical near-miss: an
      implementation that decodes the token without verifying the signature. That wrong code
      passes the criterion above and every happy-path check, and leaves the endpoint wide open
      to anyone who can base64 a JSON blob.*
- [ ] An **expired** genuine token → 401 — verify by curling with a token captured earlier and
      left past its expiry (or by temporarily setting a short expiry in the Supabase dashboard).
      *Kills: verifying the signature but disabling `exp` validation.*
- [ ] A **valid** token → the SSE stream starts and the first `data:` line parses as JSON —
      verify with `curl -N` and read the first event. *Kills: a gate so strict it rejects real
      users.*
- [ ] `/health` and `/library/sources` still answer **200** with no credential — verify with two
      `curl -o /dev/null -w '%{http_code}'` calls. *Kills: mounting the dependency app-wide
      instead of on the one route, which would break the public pages.*
- [ ] With `SUPABASE_JWT_AUDIENCE` **empty**, the forged-token criterion above still returns 401
      — re-run that exact curl in this configuration. *Kills the specific hazard introduced by
      making the audience check optional: an implementation that reaches for a broad
      `options={"verify_signature": False}` (or an equivalent catch-all) to skip `aud` and
      silently disables signature checking along with it. This is the default configuration we
      ship, so the check must hold precisely here.*
- [ ] With `SUPABASE_JWT_AUDIENCE` set to a deliberately **wrong** value, a genuine valid token
      returns 401 — verify by recreating the container with that value and re-running the
      valid-token curl. *Kills: an audience check that is wired but never actually evaluated, so
      switching it on later would be a no-op that reads as protection.*

## Slice 2 — Rate limiting

- [ ] With `RATE_LIMIT_DAILY_GLOBAL=2` and `RATE_LIMIT_DAILY_PER_USER=0`, three valid-token
      requests yield 200, 200, **429**, and the 429 body carries the global-fuse Japanese
      message — verify by recreating the container with those env values
      (`docker compose up -d --build backend`) and running the three curls in sequence. *Kills:
      a counter that is read but never incremented, or an off-by-one that lets the cap+1th
      through.*
- [ ] That same run proves the per-user cap is **off**: all three requests use one identity, so a
      per-user cap of 0 misread as "zero allowed" would have 429'd the **first** request —
      confirm request 1 returned 200. *Kills: treating `0` as a literal limit instead of as
      "disabled", which would lock every user out on day one.*
- [ ] With `RATE_LIMIT_DAILY_PER_USER=1` and a high global, the second request from one identity
      returns 429 with the **per-user** message (distinct from the global one) — verify by
      recreating with those values and running two curls. *Kills: a dormant counter that never
      actually enforces when switched on — the thing slice 2 promises is one env var away.*
- [ ] With `UPSTASH_REDIS_REST_TOKEN` set to an invalid value, a valid-token request returns
      **503**, not 200 — verify by recreating the container with the broken token and curling.
      *Kills fail-open: the single most damaging wrong implementation here, because it looks
      perfectly healthy in every other test while silently removing the spend cap.*
- [ ] Container logs for the whole slice-2 run contain no full JWT and no Upstash token — verify
      with `docker compose logs backend | grep -c "<first 12 chars of the test token>"`
      returning **0**. *Kills: debug logging that leaks a credential.*

## Slice 3 — Frontend auth

- [ ] `frontend` image builds and lints clean **in the container** — verify with
      `docker compose build frontend` and a containerized `npm run lint`. Never on the host
      (**L-001**). *Kills: a type or lint error that only CI would catch.*
- [ ] Signed out, opening `http://localhost:3000/workspace` lands on `/login` — manual browser
      step after `docker compose up -d --build frontend` and a hard refresh (**L-002**). *Kills:
      a gate that renders the workspace before the session check resolves.*
- [ ] The full magic-link round trip signs a user in and returns them to `/workspace`, where a
      generation streams end to end — manual browser step. *Kills: a callback wired to the wrong
      flow, or a token that never reaches `lib/api.ts`.*
- [ ] `/`, `/research`, `/slide`, `/library` render signed out with no redirect — manual browser
      step, all four routes. *Kills: an over-broad gate that contradicts the scope the user
      chose.*
- [ ] `/login?redirect=https://example.com` does **not** navigate off-origin after sign-in —
      manual step. *Kills: an open redirect via the `redirect` parameter.*
- [ ] Logout clears the session and a subsequent `/workspace` visit redirects to `/login` —
      manual browser step. *Kills: a logout that clears UI state but leaves the token usable.*

## Slice 4 — Environment and docs

- [ ] Every new file created across slices 1–3 is listed by `git status` — verify with
      `git status --short` and check each new path appears (**L-005**). *Kills: a new file
      swallowed by an unanchored `.gitignore` pattern, which passes every local test and 404s
      in production because CI builds from the checkout.*
- [ ] `grep -rn "SUPABASE" .env.example frontend/.env.local.example` lists the new names and
      **no values**. *Kills: a real key committed into an example file.*
- [ ] `CLAUDE.md` §3 no longer states an unqualified "No signup walls" — verify with
      `grep -n "signup wall" CLAUDE.md` and read the amended sentence. *Kills: shipping code
      that contradicts an always-on project rule (the intent map) while the rule still reads as
      current.*
- [ ] Both Vercel projects list the new env var names — verify in the Vercel dashboard, one
      project at a time (**L-007**: the deploy config must cover every target that serves this
      code). *Kills: a green local run masking a production 500 on the first chat request.*

## Deploy verification (after the first deploy of this spec)

- [ ] The first deployment's **full build log** is read for warnings before any debugging
      (**L-015**), for both projects.
- [ ] An unauthenticated `curl -X POST` against the **deployed** backend `/chat/stream` returns
      401 — this is acceptance criterion 1 and the whole point of the spec; it is verified
      against production, not only against localhost.
