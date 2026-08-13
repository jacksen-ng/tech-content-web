# Fallback — Supabase authentication + global spend fuse

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius

This spec puts a gate in front of the one endpoint the demo exists to show. Ranked by how bad
and how likely:

| Failure | Who it hits | Severity |
|---|---|---|
| Auth gate rejects valid tokens (wrong `aud`/`iss`, JWKS unreachable) | Everyone — `/workspace` is dead, public pages fine | High, and the most likely bug |
| Supabase auth emails throttled or undelivered | New sign-ins during the demo | High during the demo window, invisible in testing |
| Supabase free project auto-paused after inactivity | Everyone, without warning, after a quiet week | High, and it will happen exactly before an unannounced visit |
| Fail-closed 503 because Upstash is down | Everyone signed in; generation stops | Medium — deliberate, chosen over an uncapped budget |
| Global fuse set too low | Everyone, after N requests that day | Medium, self-inflicted, one env var to fix |
| Frontend gate loops between `/login` and `/workspace` | Everyone; public pages fine | Medium |
| Env vars missing on one Vercel project only | Everyone; symptom is a 500, not a 401 | Medium (**L-007**) |

The public thesis pages (`/`, `/research`, `/slide`) are untouched by every row above. That is
the main reason the user's "only lock `/workspace`" choice is also the safest one: the advisor
can always read the research story even when the workspace is broken.

## Detection

- Vercel backend logs: a spike of 401s with a real user id present means the gate is rejecting
  valid tokens; 401s with no user id are ordinary unauthenticated probes and are expected.
- Vercel backend logs: the ERROR line emitted on a fuse trip. It is deliberately ERROR so it is
  visible without a query.
- A 503 from `/chat/stream` means the counter store is unreachable — check Upstash first, not
  the app.
- `/health` returning 200 while `/chat/stream` 500s (not 401s) points at a missing backend env
  var, not at auth logic.
- Supabase dashboard → Auth logs for email send failures and throttling.
- The daily cron heartbeat in R2 (`cron-heartbeat.json`) is unaffected by this spec; if it goes
  stale at the same time, the cause is elsewhere.

## Rollback procedure

Every git action or delete below still needs its own approval when executed.

1. **Fastest mitigation, no deploy** — in the Vercel dashboard for `tech-content-backend`, raise
   `RATE_LIMIT_DAILY_GLOBAL`, or clear `SUPABASE_URL` to disable verification if and only if the
   operator accepts an open endpoint for that window, then redeploy. Reserved for "the advisor
   is on the call right now"; it reopens the exact hole this spec closed, so it is a minutes-long
   measure, not a state to leave the system in.
2. **Roll back the deployment** — in Vercel, promote the previous production deployment for the
   affected project. This is the preferred rollback: it is instant, needs no git action, and the
   two projects roll back independently.
3. **Revert the code** — revert the commit range for this spec on `main` and let the Git
   integration redeploy. Needed only when the bad state is already merged and further work is
   planned on top.
4. **Auth-email outage specifically** — no rollback needed. Configure custom SMTP in the
   Supabase dashboard (Authentication → Emails), or, for a demo already in progress, have the
   operator create the account in the Supabase dashboard directly so the attendee never needs
   an email.
5. **Paused free project** — resume it from the Supabase dashboard; it comes back in a few
   minutes. Prevention (follow-up, not built here): have the existing daily cron touch a
   Supabase endpoint so the project never idles a full week.
6. After any of the above, re-run `testing.md`'s deploy-verification block before calling the
   system healthy again — especially the unauthenticated-curl-returns-401 check, since step 1
   deliberately breaks it.

## Verified

- [ ] procedure actually executed or rehearsed at least once
