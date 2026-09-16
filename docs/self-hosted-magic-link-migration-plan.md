# Self-built Magic Link authentication: impact and migration plan

Status: historical planning proposal; its recommended architecture is superseded by revision 2.
Date: 2026-09-16.
Requested outcome: replace Supabase Auth completely while retaining passwordless email-link sign-in.

Current recommendation: [revision 2 — reuse an application-hosted authentication library](self-hosted-magic-link-migration-plan-v2.md).
GitHub and official-skill research changed the recommendation from a custom FastAPI auth
engine to Better Auth in the Next.js server. The text below preserves the earlier fully
custom alternative; its schema, transaction, hashing and session assumptions are NOT the
current implementation plan. Neither revision is an approved implementation spec.

This document is based on repository inspection and official documentation. No production
account inventory, cloud settings, SMTP configuration, deployment state, or delivery quota
was inspected. No accounts were exported, no messages sent, no dependencies installed, and
no application code or deployment settings changed. Recommendations below remain proposals.
The final production path must make zero Supabase requests; retaining a temporary rollback
project is optional and does not make it part of the new runtime.

## 1. Recommended direction and decision register

Build authentication inside the existing FastAPI backend. Keep the Next.js frontend and
both Vercel projects. Use a durable PostgreSQL database for identities, login challenges,
and revocable authentication sessions. Keep Upstash for existing generation limits and
short-lived conversation storage. Send transactional mail through a delivery provider.
Using managed storage or email delivery does not delegate identity verification to an
authentication provider: this application's code owns verification, sessions, and access.

| Decision | Recommended candidate | Alternative and tradeoff | Status |
|---|---|---|---|
| Account storage | Managed PostgreSQL, with Neon as the first candidate; pooled connections | Redis-only has fewer services, but needs explicit durable-account backups, restore procedures, atomic identity indexes, and capacity isolation; self-operated PostgreSQL adds host operations | Open; introducing a relational DB requires selection |
| Email delivery | Transactional email API, with Resend as first candidate; reuse existing httpx | Existing authenticated SMTP if already available; avoids another vendor but needs provider-specific delivery/retry verification | Open; domain and provider access unknown |
| Browser session | Opaque, revocable session in a host-only HttpOnly Cookie; same-origin Next.js bridge | Browser-held bearer tokens minimize proxy changes but increase script exposure; cross-origin cookies require domain/browser constraints | Recommended, not approved |
| User migration | Import existing identities, preserve UUIDs, require fresh email sign-in | Recreate accounts on first login: easier but changes IDs, loses status continuity, and requires deliberate handling of personal counters | Recommended, not approved |
| Email-link UX | Landing page with an explicit sign-in confirmation | Automatic POST on page load saves a click but may be triggered by link scanners and makes unintended account switching easier | Open; confirmation adds ONE click compared with today |
| Rollout | Short, rehearsed generation/login maintenance window; mandatory re-login | Time-limited dual authentication avoids some interruptions but adds verification and identity-mapping complexity | Recommended, not approved |
| Rollback retention | Keep old Supabase project available only as rollback standby for a proposed 7-day observation period | Immediate shutdown meets immediate removal but eliminates provider-based rollback; recovery must use the new system | Open; no deletion authorized |

No password login, OAuth, MFA, account dashboard, cloud draft sync, or general infrastructure
migration is included. Open signup remains. Public pages remain public. The daily global
generation fuse remains enabled and fails closed. Existing AI models, prompts, corpus,
research findings, and article-generation SSE event shapes are unchanged.

## 2. Verified current state

| Surface | Current implementation | Migration consequence |
|---|---|---|
| Login form | frontend/components/auth/LoginForm.tsx calls signInWithOtp with shouldCreateUser=true | Replace request target and error handling; retain Japanese UI |
| Callback | frontend/components/auth/AuthCallback.tsx waits for Supabase session then redirects | Replace with self-built token validation and invalid/expired/used states |
| Client | frontend/lib/supabase.ts uses implicit flow, persistent session and auto-refresh | New system must supply persistence, expiry and browser-state synchronization |
| Login state | frontend/hooks/useSupabaseSession.ts; consumed by workspace and Navbar | Replace with an application-owned shared session state |
| Browser API | frontend/lib/api.ts sends Supabase Bearer directly to NEXT_PUBLIC_API_URL | Route authenticated calls through same-origin bridge if Cookie design is selected |
| API verification | backend/api/auth.py verifies Supabase JWT; sub is user_id | Replace issuer/JWKS verification with opaque-session lookup |
| Generation | backend/api/routes/chat.py checks user, increments counters, then loads session_id | Preserve authentication and spend checks; add conversation ownership |
| Conversation store | backend/chat/session_store.py: session:{id}, 30-minute sliding TTL, no owner | Old records cannot be reliably attributed to users |
| Rate counters | backend/core/rate_limit.py: global UTC-day key and user-ID/day key, 48-hour TTL | Preserve existing keys and IDs; do not reset counters |
| Saved drafts | workspace page saves up to 20 items to tech_content_drafts_v1 | Browser-local, not Supabase data; no automatic cross-device migration |
| Preferences | useUserProfile.ts stores user_profile_v1 | Browser-local and currently not isolated by account |
| Editor/chat state | React state and sessionIdRef | Unsaved editor text and active chat can be lost on reload |
| Logout | Navbar calls Supabase signOut then redirects home | Implement server revocation, Cookie expiry, and multi-tab synchronization |
| CORS | backend/api/main.py has explicit origins and no allow_credentials | Simply changing Bearer to Cookie will not implement working authentication |
| Build configuration | Supabase public values in Dockerfile, compose and frontend env example | Cleanup requires rebuilding frontend, not only changing runtime env |

Current policy defaults in code are 300 accepted generation requests globally per UTC day
and a disabled personal cap (0); production values are unverified. Personal counters are
written even while enforcement is disabled. A failed generation after admission still
counts. Preserve this accounting policy.

### Findings that must shape the migration

**Conversation authorization gap:** authentication currently does not prove ownership of a
submitted conversation ID. A caller with another conversation ID can reach its loading path.
This is a code finding, not evidence of exploitation. New auth must not carry this behavior
forward. Add owner_user_id, validate it on every load/save, and issue server-generated IDs.

**Local data is not account data:** no Supabase export can migrate localStorage or unsaved
React state. Keeping the frontend origin preserves browser storage, but is not a recovery UI.
The current draft feature has a save path; this inspection found no draft-loading UI.

**Cross-browser behavior matters:** the existing implicit-flow choice explicitly supports
requesting mail in one browser and opening it in another. The proposed flow also signs in
the browser that opens the link; it must not require a secret stored only in the requesting
browser. It cannot automatically sign in the original browser on another device.

## 3. Proposed architecture and trust boundaries

```mermaid
flowchart LR
  B[Browser] -->|same-origin requests and Cookie| N[Next.js fixed API routes]
  N -->|TLS, bridge credential, opaque session| F[FastAPI authentication and chat]
  F --> P[(PostgreSQL: users, challenges, auth sessions)]
  F --> R[(Upstash: limits and owned conversations)]
  F --> E[Transactional email delivery]
  E --> M[User mailbox]
  M -->|Magic Link| B
```

The bridge covers only fixed authentication endpoints and chat. It is not an arbitrary URL
proxy. Public library requests can retain their existing path. Do not alter backend Vercel
rewrites: the existing zero-config FastAPI routing is deliberate.

Browser calls use the frontend origin. Next.js reads the host-only session Cookie and sends
its opaque value to the fixed backend as a Bearer credential over TLS. The bridge also sends
a server-only authentication key. FastAPI validates BOTH where required; the bridge key is
not a substitute for user authentication, and client-supplied user IDs are never trusted.
Strip incoming authorization/bridge/forwarded headers and reconstruct only approved ones.
Trust client IP forwarding only through the actual deployment platform and bridge contract.

FastAPI returns a newly minted session secret only to the authenticated server bridge.
Next.js sets the Cookie and removes that secret from the browser response body. Session
status responses contain user metadata, never the session secret. Cookie attributes in
production: __Host-tcw_session, HttpOnly, Secure, SameSite=Lax, Path=/, no Domain.
Local HTTP development uses a distinct development-only Cookie configuration. Preview and
production use separate stores, secrets, origins and sender/test-recipient configuration.

Set Cookie Expires/Max-Age at issuance to the session's fixed absolute expiry, proposed as
30 days. The database independently enforces the shorter rolling idle timeout. Normal status
and chat requests can touch server last-seen/idle expiry at the bounded interval, but do not
extend Cookie or server absolute expiry. Only a fresh verified login starts a new absolute
period. An idle-expired Cookie is cleared on an authoritative invalid-session response;
a transient 503 must not clear it. Browser close/reopen and idle renewal need real tests.

All session/auth responses use Cache-Control: no-store. Auth pages omit third-party scripts,
analytics and referrer leakage. Keep secrets out of response bodies, URLs, trace attributes,
and logs. A host-only Cookie cannot and need not be shared across the two Vercel domains.

### Streaming compatibility is a release gate

The Next.js chat route must forward the upstream readable stream without collecting it into
text/JSON. Preserve status, content type and SSE framing; propagate browser disconnects to
the backend where supported. Confirm first-token latency, incremental chunks, errors,
termination and function duration on an actual Vercel preview. Streaming support alone does
not prove this two-hop route works under the account's duration limits. Budget for the added
frontend function execution. If the probe fails, reconsider transport before implementation
approval; do not silently ship buffered output.

## 4. Data model and atomic behavior

Suggested tables, all application-owned and outside Supabase:

| Table | Essential fields and invariants |
|---|---|
| users | id UUID primary key; email_original; email_normalized UNIQUE; email_verified_at; status; disabled_until where relevant; created_at; updated_at; session_version |
| legacy_identities | provider; external_user_id UNIQUE per provider; user_id FK; imported_at; source_batch_id; no refresh/access tokens |
| login_challenges | id; token_hash UNIQUE; normalized_email; purpose; environment; allowed_redirect; expires_at; used_at; invalidated_at; delivery_state; delivery_id |
| auth_sessions | id; session_hash UNIQUE; user_id FK; created_at; last_seen_at; idle_expires_at; absolute_expires_at; revoked_at; session_version |
| auth_events | event type, request/correlation ID, user ID when known, coarse error category, timestamp; no raw tokens or email bodies |

For imported identities, set users.id to the existing Supabase UUID. New accounts get a
server-generated UUID. Preserve imported creation/verification timestamps with provenance;
record a fresh sign-in event after migration. Never grant a session based on an imported
verified flag alone. Preserve bans, suspension and deletion policy; do not automatically
reactivate accounts. The import audit must decide how to preserve an available deletion
tombstone/suppression policy because open signup otherwise permits recreation.

Normalize emails consistently at send, verify and import. Proposed baseline: trim whitespace,
normalize domain casing/IDNA, preserve the original address; choose local-part case matching
only after checking old data and policy. Do not strip plus aliases or dots. Case/alias
collisions go to a conflict report, never automatic merging. Canonicalization is an open
implementation detail requiring resolution before schema import.

Generate link tokens and session secrets from a cryptographically secure source with at least
32 random bytes each. Persist only their cryptographic hashes. Login challenges and sessions
are separate credentials. No custom cryptographic algorithms or JWT signing system is needed.

Validation is one short database transaction: lock/conditionally consume an eligible
challenge, recheck expiry and purpose, create/find the unique user, verify active status,
insert the session hash, and mark the challenge consumed. A rollback must leave no consumed
token without its committed session. Concurrent requests must create at most one session.
Do not keep the transaction open while sending mail or generating an article. Use database
time consistently for expiration comparisons.

If commit succeeds but the HTTP response is lost, the link is already used; the minimal
recovery is requesting a new link. Do not mint a second session by replaying a used token.
An idempotent retry design would require separately reviewed secure delivery of the original
session and is not assumed here.

Use a serverless-compatible PostgreSQL driver and pooled endpoint with a small bounded
connection budget. Verify the selected driver's registry provenance, transactions and
pooler compatibility before installation. A new database is justified by durable accounts;
it is a change to the repository's current no-business-database architecture.

## 5. Proposed authentication contract and UX

Routes below are candidate contracts. Browser paths terminate at Next.js; corresponding
backend paths are fixed and require bridge authentication. Keep existing ChatRequest and SSE
event formats stable except for structured transport errors handled outside successful SSE.

| Browser endpoint | Purpose | Response outline |
|---|---|---|
| POST /api/auth/magic-link/request | Validate email/redirect, limit requests, send mail | 202 generic acceptance; 400 malformed; 429 throttled; 503 service unavailable |
| POST /api/auth/magic-link/inspect | Non-consuming check after reading link fragment; show intended account | Minimal masked account/expiry state; no session; same abuse protections |
| POST /api/auth/magic-link/verify | Consume the one-time link after confirmation | Set HttpOnly Cookie; return user and approved relative redirect |
| GET /api/auth/session | Rehydrate client login state | 200 user/null; invalid/expired credential handled distinctly from 503 outage |
| POST /api/auth/logout | Revoke this browser session and expire Cookie | Idempotent 204 only after revocation succeeds or session already invalid |
| POST /api/auth/logout-all | Revoke all sessions for authenticated user | Internal support/optional UI; requires current valid session |
| POST /api/chat/stream | Authenticate, authorize conversation, count usage, stream | Existing SSE on success; 401/403/429/503 before streaming |

Browser write requests require JSON, a custom action header, and exact same-origin validation
at the bridge. Reject absent/foreign Origin on these browser-only POST routes. Deny cross-origin
access to these endpoints. SameSite is additional protection, not the only CSRF defense.
Test login CSRF and session switching, not just authenticated requests. A forged backend
request must fail bridge authentication; an authenticated bridge request still needs a valid
user session for protected actions.

The email uses a configured canonical frontend origin, never an untrusted Host header. Proposed
link shape: /auth/callback#token=<opaque-token>. The callback captures the fragment into memory
and promptly replaces the URL, then uses POST bodies. Do not store the token in localStorage.
Hard-refresh after capture may require reopening the email; give a recovery message. Disable
email click/open tracking. Test mail clients that rewrite URLs or open embedded browsers.

GET/HEAD of a link landing page must never consume a challenge. Recommended confirmation page
shows the intended masked account and a deliberate button, reducing scanner consumption and
unintended sign-in. If already signed in as another user, explicitly confirm account switching
and preserve unsaved editor work first. Confirmation does not claim protection against every
possible scanner; real mail-client checks remain necessary.

Persist an allow-listed destination with the challenge. Initially allow only /workspace and
documented workspace query states such as settings=1. Revalidate on the server. Never accept
an arbitrary destination from the verification body. Old Supabase callback fragments show a
specific migration/re-request message in self mode; do not try to interpret them as new tokens.

Proposed policy defaults, to approve in the spec:

| Policy | Proposed starting value | Rationale |
|---|---|---|
| Link lifetime | 15 minutes | Limits exposure while allowing ordinary mail delays |
| Resend cooldown | 60 seconds per normalized email | Basic repeated-click protection |
| Send limits | 5/email/hour and 20/trusted-IP/hour | Starting abuse bounds, adjustable for shared seminar networks |
| Global email cap | 200/day or lower provider allowance | Mail costs need a separate fuse from LLM requests |
| Session idle / absolute expiry | 7 days idle / 30 days absolute | Persistent login with a fixed re-verification boundary |
| Session touch | Throttled, e.g. at most once per 5 minutes | Avoid a database write on every read |
| Observation window | 7 days after successful cutover | Proposed rollback standby duration, not a proven requirement |

These are design defaults, not measured requirements or verified provider allowances. Add IP
verification/inspection attempt limits and a bounded global verification limit. Blocked sends
and new-user sends use indistinguishable account-status responses; never disclose whether an
email has an account. Key email limiters with keyed hashes and keep IP retention short. Treat
NAT and IPv6 normalization explicitly. Limit-store outage fails closed for email sending.

Choose and test a resend policy: recommendation is that earlier issued unexpired links remain
usable until one succeeds; that successful login invalidates outstanding sibling challenges
for the same email/purpose. Serialize the relevant per-email operations so concurrent first
sign-ins cannot create multiple accounts or evade this invalidation. This avoids unauthenticated
resend requests continually invalidating the user's pending valid email.

User-facing copy stays Japanese. States must include sending, accepted, throttled, confirming,
expired/used link, service unavailable, session expired, and migration requires re-login.
Example confirmation: 「このメールアドレスでログインします」 and 「ログインする」.
Do not report mailbox delivery merely because the provider accepted a message.

## 6. Email delivery and operations

Before production, verify ownership of a sending domain/subdomain, configure the provider's
SPF/DKIM records, and establish a DMARC policy. Do not replace existing SPF records blindly.
Confirm From/reply-to, quota, sandbox restrictions, region, billing cap and expected demo
recipient volume. None of these live details are known from this repository.

Use a small email adapter rather than spread vendor calls throughout auth logic. The existing
httpx dependency may be enough for a delivery API. Send text and HTML versions in Japanese,
with expiry and a notice that an unrequested message can be ignored. No attachments or tracking.

Persist the challenge before attempting delivery. Await provider acceptance within the request;
do not launch untracked background tasks in a serverless function. Use one idempotency key and
identical payload for bounded retries of the same delivery attempt when supported. A provider
timeout can mean accepted-but-response-lost: distinguish uncertain delivery from definite
rejection, avoid duplicate retries, and permit a still-valid received link. Persist only the
hash; raw tokens exist temporarily in process and necessarily in the outgoing email/provider.
Do not claim that the application can resend the exact token after losing process memory.

Capture provider message IDs and sanitized failure categories. Handle authenticated provider
bounce/complaint callbacks if supported, with signature validation and replay deduplication;
alternatively define a checked operational suppression procedure before launch. Automatic
retry must not send repeatedly to suppressed addresses. The provider receives user emails and
login links; update the privacy notice to reflect actual vendors, retention and purpose.

## 7. Account and application-data migration

### 7.1 Account inventory and export

During implementation preparation, use an authorized server-side admin API/export process,
not a browser publishable key. Page through the entire user inventory. Export only ID, email,
verification status/timestamp, creation timestamp, suspension/ban state, and relevant identity
provenance. Investigate unexpected OAuth/phone/anonymous records before importing them; the
current UI alone does not prove the production directory contains only email accounts.

Never export old access tokens, refresh tokens, password hashes, signing private keys, or
unrelated metadata. Keep exports encrypted outside the repository and application corpus
bucket, with restricted access and a retention deadline. Show only aggregate reconciliation
counts and masked conflicts. Remove migration credentials from the runtime after use.

Import idempotently in batches with a dry-run first. Preserve known UUIDs. Reconcile total,
verified, disabled, excluded and conflicted records; sampling alone does not establish
completeness. Test the import again without creating duplicates. Failed/conflicting rows
block cutover until explicitly resolved; do not silently skip them.

Unconfirmed accounts are not proof of ownership. They may be imported as pending with the same
ID if conflict-free, but receive no access until a fresh successful verification. A disabled
account must remain disabled even with a valid new link. Deleted identities need a deliberate
re-registration rule based on the source system's available records.

### 7.2 Credentials and sessions

Do not migrate Supabase sessions. Every user signs in again. Old JWTs and old email links cease
to grant access at cutover. Old browser tabs must show a save/re-login/reload action; never
retry generation automatically after re-login, since it could duplicate model cost.
Avoid redirecting a user away from unsaved text on a 401: preserve it in memory, offer explicit
save/copy, and re-authenticate in a separate tab when useful. A 503 is an outage, not proof of
logout, and must not clear local state.

Distinguish clients that loaded the preparation release from older tabs that never reloaded.
The preparation release can implement the new migration interactions. Earlier cached code
cannot acquire them remotely: its API error must remain compatible with the current `detail`
string handling and say in Japanese to save/copy before refreshing and signing in again.
Only its already-existing save/copy controls can be relied on. Announce/save before refresh;
do not claim automatic recovery of memory-only text on a pre-migration client.

### 7.3 Conversations

Use a new prefix such as chat:v2:<id> with owner_user_id. Unknown supplied IDs are rejected or
replaced with a newly generated server ID; never allow a caller to choose an owned record's
identity. Return a non-revealing 404 for another user's conversation. Check ownership before
counting an admitted generation and before loading/saving its content.

Do not assign old ownerless conversations to whoever presents their ID first. Stop access
through the old reader and let old session:* records naturally expire. Their 30-minute TTL is
sliding; expiration only becomes bounded after legacy readers stop refreshing it. Reset the
browser conversation ref after authentication identity changes. Conversation loss at the
boundary is explicit; editor drafts are handled separately.

### 7.4 Local drafts and preferences

Keep the current frontend origin during this migration. Do not change domains concurrently.
Existing saved data stays in the browser; no automatic upload or cross-device sync is promised.
Do not delete or silently reassign the existing unowned localStorage keys.

Recommended new writes use account-scoped keys. Treat old keys as legacy local data and offer
an explicit copy/import/export action into the signed-in account's browser namespace. This is
a small recovery affordance, not a general draft-management feature. If the user declines,
leave the original bytes untouched. Test two accounts using the same browser and migration
away/back. Preserve unsaved text on session expiry; account switching needs an explicit save
decision rather than carrying another user's editor/chat state forward.

### 7.5 Counters

Preserved UUIDs keep ratelimit:user:<id>:<day> continuity. Keep ratelimit:global:<day> and its
UTC-day boundary unchanged. Do not flush Redis or reset the day's counter during deployment.
If identity IDs must change, define an atomic mapping/counter reconciliation before admission;
the global fuse remains the ultimate budget bound. Auth/authorization failures must not invoke
the LLM. Mail and login-abuse counters are separate namespaces from generation counters.

## 8. Session lifecycle and frontend state

Implement one shared session provider/hook for Navbar and workspace. Hydrate from the session
endpoint; distinguish loading, signed out, signed in and temporarily unavailable. Synchronize
login/logout across same-origin tabs using BroadcastChannel (with a storage-event fallback),
then re-fetch server state. Never broadcast the credential itself. Revalidate on window focus.

The opaque session remains valid subject to server-side idle and absolute expiry. A successful
new login issues a new secret; no Supabase refresh-token flow survives. Check user status and
session_version during authentication, so support-driven disable/logout-all revokes access.
Logout revokes the server record and expires the browser Cookie. If revocation cannot be
confirmed, do not falsely report successful server logout; show a retry state.

On expiry/logout/account switch, block new generation, detach existing stream listeners,
abort local network work and clear account-specific chat state. A request authorized before
logout may already have incurred provider charges. Proposed policy is request-boundary
revocation, not a promise of instantaneous cancellation of an in-flight external model call.
Late responses must not repopulate the UI after a different account signs in.

## 9. File-level impact map

| Area | Files / additions | Intended change |
|---|---|---|
| Login | frontend/components/auth/LoginForm.tsx; AuthCallback.tsx; app/login/page.tsx; app/auth/callback/page.tsx | New APIs, confirmation and recovery states |
| Client auth | frontend/lib/supabase.ts; hooks/useSupabaseSession.ts; new lib/auth.ts and shared session provider | Replace SDK with application session model; retain redirect validation in a neutral module |
| Consumers | app/workspace/page.tsx; components/shell/Navbar.tsx; app/layout.tsx or AppShell | Session boundary, logout, recovery and cross-tab state |
| Browser storage | hooks/useUserProfile.ts; workspace draft save path | Account-scoped new writes and deliberate legacy-data recovery |
| Chat transport | frontend/lib/api.ts; hooks/useChatStream.ts; new app/api/auth/* and app/api/chat/stream/route.ts | Same-origin bridge, abort/error handling, unchanged successful SSE |
| Backend auth | backend/api/auth.py; new routes/auth.py, schemas/auth.py, auth service/repository/email modules | Session verification, email challenges, endpoint wiring |
| Backend integration | api/main.py; api/routes/chat.py; chat/session_store.py | Mount auth routes; conversation ownership; deployment-mode gates |
| Persistence | new versioned SQL migrations and migration/import tooling | Schema, constraints, backups, idempotent account import |
| Configuration | backend/core/config.py; .env.example; frontend/.env.local.example; compose; frontend/Dockerfile | Server-only secrets, development database, build-arg cleanup |
| Dependencies | frontend/package.json/package-lock.json; backend/requirements.txt | Eventually remove Supabase SDK; evaluate PostgreSQL driver and unused PyJWT dependency |
| Documentation | AGENTS.md/CLAUDE.md where applicable; tcw-* skills; architecture/auth docs | Supersede spec 038's authentication portion, retain its spend controls |

The only current Python JWT use found is backend/api/auth.py, but recheck before removing
pyjwt[crypto]. Historical specs retain their content and get a supersession pointer only
when implementation is approved. Do not rewrite history as though Supabase never existed.
Final runtime cleanup is separate from temporary compatibility code needed for rollback.

Candidate environment variables (names only; no values in docs):

- Backend: AUTH_DATABASE_URL, AUTH_PUBLIC_ORIGIN, AUTH_BRIDGE_SECRET, AUTH_LIMIT_KEY_SECRET,
  AUTH_MODE, AUTH_ADMISSIONS_PAUSED, AUTH_LINK_TTL_SECONDS, AUTH_SESSION_IDLE_SECONDS, AUTH_SESSION_MAX_SECONDS,
  MAIL_PROVIDER, MAIL_API_KEY or SMTP credentials, MAIL_FROM, authentication/mail limit settings.
- Frontend server: AUTH_BACKEND_ORIGIN, AUTH_BRIDGE_SECRET, AUTH_PUBLIC_ORIGIN, AUTH_UI_MODE.
- Existing Upstash and generation-fuse variables remain. No auth secret gets NEXT_PUBLIC_.
- Retirement: NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY,
  SUPABASE_PROJECT_URL, SUPABASE_JWT_AUDIENCE, SUPABASE_PUBLISHABLE_KEY build wiring.

Use independently scoped secrets for preview and production. Mail-provider secrets and
database URLs belong only on the backend. An additive deployment must not fail at startup
because self-auth settings are absent while still running in legacy mode.

AUTH_MODE selects legacy or self verification; AUTH_ADMISSIONS_PAUSED is an independent
generation-admission switch, so the selected verifier can be probed while spending remains
paused. Auth issuance during the window needs an explicit operator-test allow-list and
otherwise returns a maintenance response. The operator exemption permits authentication
probes, never bypasses normal identity verification or the global spend fuse.

## 10. Implementation slices and cutover runbook

### Phase A: decisions, inventory and executable spec

Resolve the decision register, domain/sender availability, account inventory and continuity
requirements. Prepare the five English spec files: requirement, design, implementation,
testing and fallback. Planning is authorized; implementation is not implied by this document.
The approved spec supersedes spec 038's identity-provider choice, not public-page policy or
the global request fuse. Proposed branch name: codex/self-built-magic-link; do not create it
without the repository's required Git approval.

### Phase B: small platform proof

On isolated preview data, prove: PostgreSQL transaction behavior; real email delivery to an
authorized test inbox; Cookie creation/lookup/logout; cross-browser link opening; and a
two-hop SSE response on Vercel. Check real build logs and runtime behavior. Resolve quotas,
function limits, canonical origins and mail rewriting before expanding the implementation.

### Phase C: additive implementation

Create schema and auth services. Add email request/inspect/verify and session/logout routes.
Add the bridge and shared frontend state. Implement owner-checked conversations, scoped local
writes, legacy-data recovery, stream interruption handling and migration messages. Keep legacy
runtime functional behind explicit mode settings during rollout preparation. Never accept an
invalid credential from one verifier by silently trying an anonymous path.

### Phase D: rehearsal and account snapshot

Dry-run the paginated import; reconcile conflicts; verify backup restoration into an isolated
database. Rehearse new login and rollback against separate credentials and test users. Record
deployment identifiers for BOTH projects and a known-safe compatibility release. Verify the
old project can actually send mail if it is retained as a rollback target.

### Phase E: production cutover

1. Announce/save the pending editing session before the window; keep public pages available.
2. Deploy the additive backend, still in legacy mode, and compatible frontend preparation.
   Confirm existing authentication and spending controls still work. Pin compatible deployment IDs.
3. Enter an explicit backend maintenance mode for NEW generation admissions and auth switching.
   Stop new login issuance through the app, freeze old signup/admin identity changes at the source
   where supported, and verify the freeze server-side. Drain/observe active requests; do not
   assume pausing admission stops already-running streams.
4. Take the final account snapshot/delta, including status changes. Reconcile counts and UUIDs.
   Reconfirm global/personal counters were not reset. Source changes after the snapshot must be
   excluded by a verified freeze or captured by another delta; hiding the login form is insufficient.
5. Deploy the new frontend mode and activate the backend self-auth mode while admission remains
   paused. Probe the version/mode pair and operator login. Configuration changes requiring a
   deployment must complete on each Vercel project before resuming traffic.
6. Resume admissions. Old Supabase tokens and old callback formats are rejected with a re-login
   path; there is no indefinite dual-auth acceptance. Start only owner-checked new conversations.
7. Verify real mail -> confirmation -> Cookie -> session -> incremental article output -> logout.
   Verify old tabs fail safely and preserve editable work, and public routes remain open.

Keep the frontend origin stable throughout. Keep the old service only for the approved
observation period, with no new runtime requests to it. Do not send unsolicited bulk migration
emails; any user notification campaign needs its own explicit send authorization.

### Phase F: observation and retirement

Observe email acceptance/bounce, login verification outcomes, session 401/503, database
connections, rate limits, account counts, SSE behavior and costs. Use sanitized metrics, not
credential-bearing logs. Before retirement, prove that newly built frontend/backend paths
make no Supabase calls and work when Supabase access is blocked in the test environment.

Only then retire legacy verifier/SDK/env wiring and obsolete config in a scoped cleanup,
rebuild and verify again. Deleting the Supabase project, exported PII, old files or backups
requires the repository's per-action approval. Do not reuse the historical spec 038 fallback
suggestion of disabling authentication; this migration always fails closed.

## 11. Verification matrix

All rows below are PLANNED, not passed. Run automated checks, scripts, lint and builds in
containers. Recreate running containers before browser checks; a build alone is insufficient.

| Test group | Method | Required evidence |
|---|---|---|
| Challenge lifecycle | Container integration tests against real isolated PostgreSQL | Expired, consumed, invalidated, malformed, wrong-purpose and wrong-environment tokens rejected |
| Atomic consumption | Concurrent verify requests and injected transaction failures | One challenge creates at most one session; rollback is consistent |
| Identity uniqueness | Concurrent first-login/resend tests | Unique normalized account; sibling invalidation policy holds |
| Mail failures | Provider adapter fault injection and authorized live inbox test | Rejection/timeout/retry distinguished; no duplicate sends; real delivery separately observed |
| Scanner behavior | GET/HEAD and simulated prefetch before manual confirmation | No consumption by landing-page access |
| Cookies | Browser checks on local/preview/production | Correct scope/flags; no credential in JS-readable storage or browser response JSON |
| Cross-browser | Request on one browser, open authorized mailbox link in another | Opening browser authenticates; requesting browser is not falsely shown as authenticated |
| Auth/CSRF | Foreign/missing Origin, custom-header omission, direct backend and spoofed proxy requests | No session issuance or generation admission through bypass paths |
| Redirect safety | Absolute/protocol-relative/backslash/encoded/whitespace URL cases | Server restricts destination to approved internal routes |
| User status | Imported active/pending/banned users and session_version change | Fresh mailbox proof required; banned users cannot sign in or keep access |
| Conversation ownership | Two real test identities with exchanged IDs | Other user's record never loaded/saved; ownerless legacy records not claimed |
| Fail closed | Drop database and rate-store connectivity independently | 503, zero model admissions; public pages remain usable |
| Migration | Dry-run and two actual imports into isolated database | Count reconciliation; same UUIDs; collision quarantine; idempotence |
| Counters | Preseed real namespace-equivalent counters then cut over | No reset; UTC boundaries and rejected/accepted accounting preserved |
| Local data | Two accounts, old draft/profile keys, auth expiry and account switch | No silent reassignment/deletion; saved bytes retained; unsaved text recoverable before navigation |
| Tabs/logout | Two tabs plus an active stream; browser close/reopen and idle-boundary tests | Session persists across restart while valid; idle renewal never extends absolute expiry; logout synchronizes and stale streams cannot write into another account |
| SSE/platform | Real Vercel preview incremental stream, timeout/disconnect tests | No buffering, compatible duration, abort behavior recorded |
| Old clients | Both preparation-release tabs and older cached frontend; old email links | Preparation UI offers recovery; older code gets a compatible save-before-refresh error and retains existing save/copy controls; no anonymous fallthrough or automatic generation retry |
| Rollback | Rehearsal with imported and new-only users | Known limits visible; counters/data preserved; old links handled |
| Final independence | Block Supabase in test and exercise whole new flow | No runtime dependency; current builds no longer require Supabase configuration |
| Regression | Container lint/build + guided-writing browser path | Brief, outline confirmation, generation/editor and public pages still work |

Before claiming code-review/security-review gates passed, verify they are callable. Those
named gates were not invoked in this planning task and are not reported as passed. If absent
during implementation, record the gap and perform focused checks without relabeling them as
the unavailable gate. Dependency changes require provenance checks and an audit that separates
new findings from existing advisories. Test results are written only after execution.

## 12. Rollback and failure recovery

### Before production cutover

Leave the old mode running. The new tables and preview infrastructure are additive. No
destructive downgrade or counter clearing is necessary. Repair the candidate and repeat its
failed criterion; do not widen the migration until the platform proof and import reconcile.

### After cutover, while legacy standby exists

If mail delivery, session creation, or SSE is broken, pause new generation admissions, inspect
sanitized errors, and choose repair-forward versus rollback. For authorization bypass or
cross-user access, pause immediately and revoke affected new sessions before reopening.

Recommended rollback artifact is a rehearsed compatibility release that supports legacy
Supabase authentication AND the new owner-checked conversation namespace. Do not blindly
redeploy the original ownerless session reader or expect old code to understand new Cookies.
Rollback frontend and backend as a matching pair while paused, then test with an imported
user before resuming. Users must re-login via the old method. Self-issued links display a
re-request message and never get interpreted as old Supabase fragments.

Imported users retain their UUID and existing counters. **New-only users are not automatically
present in Supabase.** Recommended emergency rollback policy is to deny those users temporarily
with a recovery message rather than silently recreate a different identity. The rollback
release must restrict legacy admissions to the reconciled imported-ID set; if it cannot
reliably do that, keep generation paused. If seamless support for new-only users is required,
design and rehearse an explicit reverse migration/verified identity mapping before launch.
Restoring old open signup alone does not restore identity continuity.

Preserve the new account database, owned conversations, local browser drafts, and all spend
counters during rollback. Do not copy new records into the legacy unowned namespace. A
database-outage rollback needs an independently available import-ID manifest and the preserved
old accounts; rehearse this failure rather than assume the broken database is readable.

The imported-ID manifest alone is insufficient: maintain a separately recoverable security
change journal during observation for post-cutover disable/ban, deletion, identity/email
changes and session revocations. Legacy admission must apply those changes too, including
rejecting pre-revocation legacy tokens where required. If the journal is unavailable or its
freshness cannot be established, remain paused. Do not reactivate a recently blocked user
merely because the old provider still accepts that user's email or token.

### After Supabase retirement

Provider rollback is unavailable. Recover through a previous self-auth release, delivery
adapter recovery, and database restore. A restore must invalidate restored login challenges
and sessions before traffic resumes, because a snapshot can otherwise resurrect consumed
links or revoked sessions. Preserve users and review writes after the backup; require re-login.
Restore into an isolated target first, verify reconciliation, then explicitly cut over. Record
backup interval, recovery-point tolerance and recovery-time target after selecting the service;
no untested recovery-time promise is made here.

Reapply post-backup security changes from the independent journal before permitting login.
This includes disabled/deleted accounts and email/identity changes, not just sessions. When
those changes cannot be reconstructed reliably, quarantine affected identities or keep access
paused pending reconciliation. Require a restore test where a user was disabled after the
snapshot; fresh mailbox verification must not reactivate that user.

### Maintenance and cleanup

Define an operational job for expired challenges/sessions and event retention. Do not add it
to the crawler implicitly or assume current Vercel scheduling entitlements. Select a supported
scheduler and document bounded batches, authentication and failure monitoring in the spec.
Routine runtime expiry/revocation is part of the proposed feature; operator-driven destructive
migrations, file removals and project deletion remain explicit approval actions.

## 13. Effort, cost and prerequisites

Planning estimate, not a delivery promise: approximately 6-10 focused engineering days for
the recommended scope, plus domain/DNS/provider waiting time and the proposed observation
period. Rough allocation: decisions/spec/platform proof 1-2; auth storage/API/mail 2-3;
frontend/stream/ownership 1-2; migration rehearsal/security/rollout 2-3. Missing service access,
dirty identity data, unavailable security gates or failed platform probes extend this estimate.

Cost components: sending domain if absent; email volume and provider plan; durable PostgreSQL
compute/storage/backups; extra Vercel bridge invocations/stream duration; existing Redis
operations. No price or free-tier sufficiency has been verified for the user's account. Set
provider budgets and the independent global email cap before opening signup on the new flow.

Implementation prerequisites to resolve:

1. Database option and hosting account; backup/restore capabilities and acceptable recovery loss.
2. Owned sender domain, DNS access, mail provider and spending ceiling.
3. Permission for one-time minimal account export; actual users/status/conflict inventory.
4. Acceptance of mandatory re-login, temporary conversation reset and optional confirmation click.
5. Maintenance window, rollback standby policy and temporary new-only-user limitation on rollback.

This plan's scope is auth migration in the existing AI-coding writing app. It does not alter
the research vertical, quality claims, audience-fit decisions or sibling repository boundary.
Relevant harness lessons applied: L-017 behavior-based deployment verification; L-018 redirect
allow-listing; L-016 adversarial verification; L-006 no unexecuted PASS claims; L-015 real
platform probes. Container build/run rules remain in force.

## 14. Sources

Official documentation checked on 2026-09-16; source capabilities are not proof of current
account configuration. The architecture and numeric defaults above are project proposals.

- [Supabase admin listUsers](https://supabase.com/docs/reference/javascript/auth-admin-listusers): server-side, paginated inventory route; no need to export active credentials.
- [Supabase email-template limitations](https://supabase.com/docs/guides/auth/auth-email-templates): prefetching and link rewriting can affect one-time links; relevant even when replacing Supabase.
- [OWASP token guidance](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html): random, expiring, single-use tokens and abuse controls; applied to mailbox verification here.
- [OWASP session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html): session lifecycle and browser Cookie protections.
- [OWASP CSRF guidance](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html): Origin checks/custom headers; SameSite alone is insufficient.
- [PostgreSQL locking](https://www.postgresql.org/docs/current/explicit-locking.html): transactional row locking for concurrent consumption.
- [Neon pooling](https://neon.com/docs/connect/connection-pooling): official search result confirms pooled endpoint pattern; full page fetch failed in this research session, so verify details during the proof.
- [Next.js cookies](https://nextjs.org/docs/app/api-reference/functions/cookies): route-handler Cookie operations.
- [Vercel streaming](https://vercel.com/docs/functions/streaming-functions): streaming capability; actual plan limits and the proposed bridge still require a deployed probe.
- [Resend verified domains](https://resend.com/docs/dashboard/domains/introduction): owned verified sending domains and tracking controls.
- [Resend idempotency](https://resend.com/docs/dashboard/emails/idempotency-keys): deduplicating repeated identical email API attempts; verify selected provider behavior before relying on it.
