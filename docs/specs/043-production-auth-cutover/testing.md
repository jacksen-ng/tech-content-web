# Testing — Production auth cutover

- **Status:** implemented (closed 2026-10-01)
- **Spec:** 043-production-auth-cutover

Every method below names the failure mode it must go red on, per lesson L-016. A method that would
pass under that failure mode is not a method. Results are recorded in `testresults.md`, and per
lesson L-006 a row becomes PASS or FAIL only after its method has actually run.

## Slice 1 and 2 — settings and inert redeploy

- [ ] **T1 — every required setting is present on the right project.**
  Method: list production variable names for both projects and diff against the two tables in
  `implementation.md`. Separately assert locally that `BETTER_AUTH_SECRET`,
  `AUTH_BRIDGE_SECRET`, `AUTH_JOURNAL_KEY` and `AUTH_JOURNAL_TRANSPORT_SECRET` are pairwise
  distinct and that the journal key decodes to exactly 32 bytes.
  Failure mode it must catch: a variable typed into the wrong project, a forgotten variable, or a
  secret reused across two roles. A distinctness check is required because `journal-config.mjs`
  refuses to construct on reuse, and that refusal would otherwise surface only as a login failure
  after the flip.

- [ ] **T2 — the preparation redeploys change nothing user-visible.**
  Method: after both redeploys and before any flip, assert `GET /api/auth/session` returns exactly
  `{"mode":"supabase"}`, and that `/`, `/research`, `/slide` and `/library` each return 200.
  Failure mode it must catch: `AUTH_MODE` set too early, or a redeploy that broke the build. The
  exact-body assertion is required because a 200 alone would pass even if the mode had flipped.

## Slice 3 — journal

- [ ] **T3 — the production journal is initialized and clean.**
  Method: run `journal-admin.mjs --operation=initialize` without `--apply` after the apply step and
  assert the printed JSON reports `initialized: true`, `revision: 1` and `pendingOperation: null`.
  Failure mode it must catch: an apply that appeared to succeed but left no head, or one that
  published an intent without binding its cursor. Reading back through the same read-only path that
  the runtime uses is required because a zero exit code from the apply command alone does not prove
  a readable head exists.

## Slice 4 — the flip

- [ ] **T4 — both sides flipped, not just the frontend.**
  Method: assert unauthenticated `GET /api/auth/session` returns 401 with a
  `x-tcw-auth-mode: better-auth` header; assert `GET /api/auth/jwks` returns 200 with at least one key whose
  curve is P-256; and assert an unauthenticated `POST /chat/stream` directly against the backend
  origin returns 401 rather than 503.
  Failure mode it must catch: a one-sided flip. The frontend checks alone would pass while the
  backend still verified against Supabase. The 401-versus-503 distinction is the discriminator,
  because the backend's new verifier returns 503 when its issuer, audience, JWKS URL or bridge
  secret is missing and 401 only once that configuration is complete.

## Slice 5 — real behavior

- [ ] **T5 — a real magic link arrives and completes sign-in.** Owner: the user.
  Method: request a link for the user's address, then the user confirms in their own inbox that the
  message arrived, that the sender is `login@auth.jacksen-ng.com`, and that pressing the
  confirmation button lands on `/workspace` signed in.
  Failure mode it must catch: Resend accepting the request while delivery fails, or a mail client
  stripping the URL fragment that carries the token. Provider acceptance is not receipt, so the
  inbox observation cannot be replaced by the API response.

- [ ] **T6 — generation streams incrementally across both hops.**
  Method: with an authenticated session, start a generation through the same-origin bridge and
  record the wall-clock offset of the first SSE data line and of the final event. Assert the first
  data line arrives at least one second before the final event.
  Failure mode it must catch: either hop buffering the whole response. A plain "output appeared"
  check would pass under full buffering, which is the single most likely platform failure in this
  cutover and the one that would silently destroy the spec 032 progress timeline. If total
  generation time is under one second the criterion is inconclusive, not passed.

- [ ] **T7 — logout actually revokes the server session.**
  Method: capture the session cookie, log out, then replay that exact cookie value against
  `GET /api/auth/session` and against a generation request; assert neither is served as
  authenticated.
  Failure mode it must catch: a logout that clears the browser cookie but leaves the database
  session alive. Replaying the old value is required because observing a logged-out UI would pass
  under that bug.

- [ ] **T8 — public pages stay open throughout.**
  Method: assert `/`, `/research`, `/slide` and `/library` return 200 while signed out after the
  flip.
  Failure mode it must catch: the wall extending past `/workspace`, which would break the
  CLAUDE.md §3 decision and the demo north star.

## Rollback availability

- [ ] **T9 — the rollback target is intact.**
  Method: confirm the Supabase project reports healthy, and confirm by reading
  `backend/core/config.py` and the three frontend `AUTH_MODE` reads that removing the variable
  restores Supabase selection without a code change.
  Scope limit: this verifies availability only. An actual rollback is not executed as part of a
  successful cutover. If T4 through T7 fail, executing `fallback.md` becomes the real rehearsal and
  its outcome is recorded here.
