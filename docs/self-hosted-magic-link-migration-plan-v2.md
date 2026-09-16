# Self-hosted Magic Link migration, revision 2: reuse an authentication library

Status: revised planning proposal, NOT approved for implementation.
Date: 2026-09-16.
Supersedes the recommended architecture in [revision 1](self-hosted-magic-link-migration-plan.md).

## 1. Outcome and material change

Replace Supabase completely with application-hosted Better Auth, provisionally running in
the existing Next.js project's Node.js server runtime. Better Auth manages email-link
verification and browser sessions against an application-owned PostgreSQL database.
FastAPI remains the article-generation backend and enforces authenticated identity,
conversation ownership and the global spending fuse. An email provider only delivers mail.
The final login and generation paths make no Supabase requests.

The first proposal placed a custom authentication engine in Python. GitHub research changes
the recommendation: reuse a maintained authentication library and write only the app-specific
integration, policy and migration code. This moves authentication ownership to Next.js server
routes; it is an architecture choice requiring approval, not an implemented change.

No package or skill was installed, no third-party code executed, no accounts exported, no
emails sent, and no application code or hosting settings changed during this research.
Live account counts, sender configuration, budgets and deployment entitlements remain unknown.

## 2. Open-source comparison

| Candidate | Verified capabilities / status | Fit for this repository | Decision |
|---|---|---|---|
| [Better Auth](https://github.com/better-auth/better-auth) | MIT TypeScript library; official Magic Link, database sessions, Next.js integration, JWT/JWKS plugins | Runs inside existing Next.js server; can retain FastAPI's JWT verification shape; no additional permanent auth server | Recommended candidate, subject to proof and approval |
| [Auth.js / next-auth](https://github.com/nextauthjs/next-auth) | ISC; email Magic Link support; its README now recommends Better Auth for new projects | Could run in Next.js; email verification still requires storage; limited benefit for a new migration | Secondary option, not preferred |
| [SuperTokens Core](https://github.com/supertokens/supertokens-core) and [Python SDK](https://github.com/supertokens/supertokens-python) | Passwordless links and FastAPI integration; core Apache-2.0 with separately licensed enterprise area | Keeps auth integration in Python, but self-hosting adds a Core HTTP service plus PostgreSQL and its operations | Strong alternative if Python ownership is essential |
| [FastAPI Users](https://github.com/fastapi-users/fastapi-users) | MIT; maintenance mode with security/dependency updates; standard user/password/email-verification flows | Does not supply the complete ready-made Magic Link lifecycle needed here; still substantial custom work | Not recommended for this task |
| Fully custom Python implementation | Full control; revision 1 outlines responsibilities | Highest responsibility for token lifecycle, session behavior and continuing security maintenance | Fallback only if library constraints prove unacceptable |

Better Auth's live npm metadata and GitHub release endpoint both reported **1.7.5**, released
2026-09-14. Registry metadata points to the official better-auth/better-auth repository and
declares Next.js 16 / React 19 peer compatibility. That is a candidate version, not a test
result. Pin the approved version and inspect its lockfile; do not install an unbounded latest.
Sources: [release](https://github.com/better-auth/better-auth/releases/tag/v1.7.5),
[registry metadata](https://registry.npmjs.org/better-auth/latest),
[Next.js integration](https://better-auth.com/docs/integrations/next).

Auth.js security review also found a newer email-normalization advisory whose published
patch field is pending. Older email-fix version numbers do not establish that the newer issue
is fixed. [Auth.js advisory](https://github.com/nextauthjs/next-auth/security/advisories/GHSA-7rqj-j65f-68wh).
SuperTokens' extra service, isolation and version matrix are documented in its
[self-hosting guide](https://supertokens.com/docs/deployment/self-host-supertokens) and
[compatibility table](https://supertokens.com/docs/references/compatibility-table).

## 3. Skills found and how to use them

The official [better-auth/skills](https://github.com/better-auth/skills) repository is linked
from [Better Auth's own skills documentation](https://better-auth.com/docs/ai-resources/skills).
The inspected repository tree was commit **20c9e88a5c007461a703f1c213572b073196113e**.

| Skill path | Use in this task | Treatment |
|---|---|---|
| [better-auth/best-practices/SKILL.md](https://github.com/better-auth/skills/blob/20c9e88a5c007461a703f1c213572b073196113e/better-auth/best-practices/SKILL.md) | Version-matched config, database adapter, session behavior and plugin integration | Read; recommended implementation reference |
| [security/SKILL.md](https://github.com/better-auth/skills/blob/20c9e88a5c007461a703f1c213572b073196113e/security/SKILL.md) | Cookie/origin configuration, distributed limiting, secrets and logging | Read; use with source verification |
| [better-auth/create-auth/SKILL.md](https://github.com/better-auth/skills/blob/20c9e88a5c007461a703f1c213572b073196113e/better-auth/create-auth/SKILL.md) | Framework/database inventory and staged migration outline | Reviewed as planning guidance; skip generic signup/password/OAuth scaffolding |

Skills are agent instructions, not authentication software and not proof of security.
Read only relevant skills; password, organization and MFA skills are outside this request.
Do not copy sample logging of tokens/emails, wildcard preview trust, memory-only production
limits, or optional cookie caching into this app. Repository rules and the user's specified
Magic Link scope take precedence over generic skill examples and questionnaires.

If later requested, install only the selected skill paths at an audited revision. The
official quick-install command is not authorization to run a remote installer now. Any CLI
used for schema generation must also be version-pinned and registry-verified before execution
inside a container. No proposed skill installation bypasses the repository spec gate.

## 4. Research findings that change revision 1

| Earlier proposal / assumption | Revised treatment |
|---|---|
| Write a Python auth repository, challenge consumer and session engine | Use Better Auth's schema, adapter and supported server APIs in Next.js |
| All stored credentials are hashes | Explicitly configure Magic Link storeToken=hashed. Do NOT assume Better Auth's session-token field is hashed; its schema documents a session credential field. Protect database/backups and verify actual storage before approval |
| Challenge consume, user upsert and session creation form one application transaction | v1.7.5 source consumes verification before later user/session steps; do not promise rollback restores a link if later work fails. Require at-most-once consumption; recovery is a fresh link |
| Seven-day idle plus thirty-day absolute expiry | Not automatically provided by expiresIn/updateAge. Recommend a fixed seven-day session with refresh disabled for first release; rolling/absolute policy is an explicit alternative |
| Build a generic verification inspection endpoint | Omit unless consent UI requires it. Keep a simple confirmation page and supported verify call; avoid depending on private adapter methods |
| Automatically invalidate sibling links after one login | Not verified as a plugin behavior. Recommend independently single-use, expiring links; sibling invalidation is optional custom policy and not silently promised |
| Remove PyJWT when Supabase goes away | Retain PyJWT for verifying application-issued JWTs from Better Auth's JWT plugin |
| Database and mail secrets live in FastAPI | Move AUTH database, Better Auth secret and mail delivery credentials to Next.js SERVER configuration; AI and generation Redis secrets remain in FastAPI |

These are changes to unapproved proposals. If hash-only session persistence or the original
combined idle/absolute policy is required, resolve that gap before selecting this library;
do not fork or rewrite its session subsystem without a separate decision.
Sources: [Magic Link docs](https://better-auth.com/docs/plugins/magic-link),
[pinned plugin source](https://github.com/better-auth/better-auth/blob/v1.7.5/packages/better-auth/src/plugins/magic-link/index.ts),
[session docs](https://better-auth.com/docs/concepts/session-management).

## 5. Recommended architecture

```mermaid
flowchart LR
  B[Browser] -->|same-origin Cookie| N[Next.js server: Better Auth and app routes]
  N --> P[(PostgreSQL: library schema and app policy)]
  N --> E[Email delivery provider]
  E --> M[Mailbox Magic Link]
  M --> B
  N -->|short-lived JWT plus bridge credential| F[FastAPI: verification, ownership, generation]
  F --> R[(Existing Upstash: generation limits and owned chat)]
```

The browser uses a secure, host-only HttpOnly Cookie on the frontend origin. Next.js owns the
session and validates it against persistent storage. No cross-Vercel-domain Cookie sharing is
required. No Supabase hosting, SDK, keys or identity endpoint remains in the final flow.

For a generation request, Next.js verifies the real session with cookie-cache bypassed,
checks account status, obtains a short-lived JWT through the library's server API, and
forwards the existing ChatRequest to FastAPI. It also sends a server-only bridge credential.
The browser never receives that credential or the internal JWT. FastAPI requires both bridge
authentication AND a valid JWT, then authorizes conversation ownership and counts usage.
Neither a caller-supplied user-ID header nor the bridge key alone is sufficient.

Use the library's JWT plugin rather than inventing a signing format. Configure a fixed issuer,
backend-specific audience, subject = stable user ID, minimal payload, proposed 60-second
expiration, and ES256 to align with existing Python verification. Verify all of signature,
algorithm, issuer, audience, expiry and subject. Do not inherit the current disabled audience
check. Restrict token lifetime/issued-at as appropriate and test clock skew and rotation.
Public JWKS is expected; private keys remain encrypted under library configuration and are
never sent to the backend. Keep a bounded JWKS cache and distinguish outage from bad token.
The existing Supabase JWT cannot be accepted under the new issuer.

The bridge must reconstruct trusted headers and never forward arbitrary client authorization,
bridge credentials, backend URLs or claimed identity. Protect its POST route with exact
same-origin checks, required JSON/custom header, and the real session. The backend also
requires the bridge credential, so a browser cannot bypass fresh session checks by obtaining
or replaying a short JWT directly. A request already admitted before logout can finish; do
not promise instant cancellation of external provider work.

This is a narrow server-to-server integration, not a new public token API. JWT docs distinguish
the opaque session Cookie from the plugin JWT and cookie-cache JWT. They are not interchangeable.
Source: [JWT plugin](https://better-auth.com/docs/plugins/jwt).

### Alternative transport

Browser-held short JWTs sent directly to FastAPI avoid the extra streaming hop, but introduce
a revocation delay and browser-readable credentials. Keep this as a decision if the Vercel
streaming proof fails; do not silently switch to it. A Python-owned SuperTokens service is the
other architecture option, with extra infrastructure costs described above.

## 6. Public routes and library integration boundaries

Prefer thin application-owned route handlers using documented auth.api methods. Expose only
the required surface; do not blindly mount every plugin endpoint. No private library adapter
calls or custom reimplementation of token consumption are part of the recommended scope.

| Public route | Behavior |
|---|---|
| POST /api/auth/magic-link/request | Validate email, enforce mail budget, call library sign-in, return generic acceptance |
| GET /auth/callback | Render consent/recovery UI; never consume a link on GET/HEAD |
| POST /api/auth/magic-link/verify | Same-origin confirmation; invoke supported library verify API server-side; propagate Cookie; sanitize body/redirect |
| GET /api/auth/session | Call library session API; return allow-listed user/state metadata only |
| POST /api/auth/logout | Library sign-out, persistent revocation and Cookie expiry; no false success on storage failure |
| GET /api/auth/jwks | Serve library public verification keys for FastAPI |
| POST /api/chat/stream | Fresh session check, internal JWT and bridge auth, unbuffered backend stream |

Personalized session, verification, logout and chat responses use Cache-Control: no-store.
Server-side authentication queries and chat forwarding must not use cross-request caches.
The library cookieCache option does not control Next.js/CDN/HTTP caching. Public JWKS can
use a separate bounded cache that honors rotation. Test alternating users against the same
routes to prove responses and authentication state are not reused across accounts.

The library's default verify endpoint is a GET and can return a raw session token when called
without a callback. The adapter layer must not forward that JSON blindly. Preserve Set-Cookie
headers correctly, remove credential-bearing headers/body fields and use an approved redirect.
The JWT plugin can emit set-auth-jwt headers; disable that behavior for browser-facing responses
and keep token issuance server-only. Do not expose unused /token, token-signing helpers, raw
verify GET, or unfiltered get-session endpoints through another catch-all path. Test URL
normalization and alternate route forms. Use supported server calls without exposing those
HTTP paths; prove this works before adopting the wrapper design.

Request and verify facades must provide their own tested abuse protection because direct
server API calls must not be assumed to traverse every HTTP middleware/rate-limit layer.
Retain library CSRF/origin checks; wrappers add stricter app constraints rather than disabling
library defenses. Unexpected methods and content types fail closed.

The email callback uses a configured canonical origin and a fragment token captured into
memory then cleared from the URL. The mail adapter uses the plugin-provided token to form
the application's confirmation link. It must not send the plugin's auto-consuming URL.
Confirmation is an explicit user action; cross-browser opening remains supported. Test URL
rewriting in real email clients and disable click/open tracking. No non-consuming user lookup
is promised: a minimal consent page can explain that it signs in the account receiving the
email; authenticated account switching needs an explicit warning/save decision.

Initially pin callback destination to /workspace; allow additional internal states only by
server allow-list. The pinned plugin source does not persist callback destination in the
verification payload, so do not claim an arbitrary redirect is cryptographically bound to
the emailed token. Never trust callback metadata supplied by the browser.

## 7. Database, session and application policies

Generate the candidate schema from the pinned version and selected plugins in an isolated
database, review it, then commit versioned migration artifacts once authorized. Expected
library models include user, session, account, verification and JWT plugin jwks; include only
the schema required by actual configuration. Do not maintain a parallel Python auth schema.
Use PostgreSQL with the documented direct adapter and a small pooled pg connection budget
as the first candidate. Do not add Prisma/Drizzle solely for this migration.
Source: [PostgreSQL adapter](https://better-auth.com/docs/adapters/postgresql).

Add minimal application-owned identity-import/status/audit records where the library schema
does not encode the required policy. Banned, disabled and deleted identities need checks
both before session issuance and before every generation admission. Do not expose new admin
endpoints or add an admin plugin merely to store a status field. Treat policy fields as
server-only, non-user-writable fields and test all write paths.

Recommended initial session policy is seven days fixed, disableSessionRefresh=true,
cookieCache disabled. Cookie expiry must match the server expiry; browser close/reopen must
retain a valid session. Longer fixed sessions or rolling seven-day sessions are alternatives.
Rolling plus an absolute thirty-day boundary needs additional verified policy and is not
assumed to be a two-option library setting. Logout and user-state changes are checked on
the next admission, with in-flight generation caveats noted above.

Use a small shared app session hook around the sanitized facade. Preserve loading/outage/
signed-in/signed-out states, same-origin tab notification and focus revalidation. Never return
an entire library session record simply to drive the Navbar. Credentials do not enter
localStorage, application logs or client-readable response bodies.

Keep verification and sessions in PostgreSQL initially. Do not add secondaryStorage casually:
the library can move sessions/verification to it, and atomic verification consumption requires
the correct backend capability. Existing Upstash remains the generation store. Persistent
email/IP/global admission counters can use explicit atomic Redis operations in separate auth
namespaces; verify the JS-side adapter/API rather than assuming a Python client is reusable.

Proposed defaults, all subject to approval: link expiry 15 minutes; resend cooldown 60 seconds;
5 sends/email/hour; 20/trusted-IP/hour; global 200 sends/day or the lower provider allowance.
Use atomic limits for actual mail-cost bounds, including in wrappers. Configure persistent
library HTTP limits where any library HTTP route is exposed. No in-memory production limiter
is accepted as a cross-instance budget. Outage refuses sends; messages do not enumerate users.

Use library email semantics consistently during import and login. Audit normalization against
the selected version and existing addresses before assuming equivalence. Quarantine case,
Unicode and alias collisions; do not silently merge them. Preserve original email metadata
only when needed, with restricted access. Random link generation remains the library's vetted
default unless a concrete gap is demonstrated.

## 8. Security and maintenance evidence

The research is NOT a security gate pass or a full dependency audit. Pinning a recent release
does not establish that every package/advisory is harmless.

| Finding | Consequence for this plan |
|---|---|
| GHSA-qq9h-g4jm-xgf3: prior Magic Link/email-OTP pre-account hijacking when password signup was also enabled; patched on the documented release lines | Candidate 1.7.5 is beyond listed affected ranges; enable only Magic Link, do not scaffold password signup; add imported-unverified-account tests |
| GHSA-fmh4-wcc4-5jm3: organization invitation advisory still has configuration-dependent affected-version metadata >=1.6.14 | Organization plugin is excluded; record this as a known advisory with non-applicability contingent on configuration, not a clean audit |
| Magic Link defaults to plain verification-token storage | Explicit storeToken=hashed; prove stored values differ from emailed tokens |
| Session cache can delay revocation visibility | Disable for generation authorization; test revoke/disable then immediate new request |
| Verification consume precedes session creation in the pinned implementation | Fault-injection test; explain fresh-link recovery; no claim of whole-flow transaction rollback |
| Generic example routes may expose token-bearing JSON/headers | Sanitize facades and restrict HTTP surface; test there is no alternate raw route |

Sources: [Magic Link advisory](https://github.com/better-auth/better-auth/security/advisories/GHSA-qq9h-g4jm-xgf3),
[organization advisory](https://github.com/better-auth/better-auth/security/advisories/GHSA-fmh4-wcc4-5jm3),
[security index](https://github.com/better-auth/better-auth/security/advisories).

Before installation verify better-auth, the selected pg driver, development types and any CLI
against their official registries and repositories. Only better-auth's top-level identity,
license, release and peer ranges were grounded in this research. Audit the resulting exact
lockfile in a container and separate introduced findings from pre-existing advisories. Keep
optional SSO, organization, password, payments, API-key and OAuth-provider plugins disabled.
Track upstream security releases as an operational responsibility; no recurring automation
has been created. Do not execute downloaded sample code or one-command setup scripts.

## 9. Migration: preserve identity, replace sessions

The earlier code findings still apply: Supabase sub is used as user_id; generation counters
include that ID; Redis conversation records lack owner_user_id; drafts/preferences are local
browser data. Using a library does not migrate or fix these automatically.

### Account directory

Export the minimal paginated Supabase inventory through an authorized server-side process:
ID, email, verification and creation data, status/ban data and needed provenance. Inventory
unexpected providers/anonymous users. No passwords, refresh/access tokens or private signing
keys are needed. Encrypt temporary exports outside the repository/corpus and set retention.

Import into the GENERATED Better Auth schema plus app policy records, preserving the exact
old UUID as the new user ID. Map emailConfirmedAt to library emailVerified plus optional
historical timestamp metadata; do not invent old display names. Determine required account
rows from the selected plugin/version rather than fabricating password accounts. Test an
imported user with preserved ID and then a newly created user against Python and rate keys.

Run dry-run, collision report, real isolated import, and repeat import to demonstrate
idempotence. Reconcile all rows, including pending and suspended accounts. Old verified flags
do not grant a session; everyone proves mailbox access again. Pending users can retain IDs
but remain unverified until the new flow succeeds. Preserve suppression/deletion policy and
ban changes throughout observation. Actual source data and admin access remain unverified.

### Login credentials

Do not import old Supabase sessions or translate their tokens into library sessions. All
users re-login. Old emails show a re-request message. Cached clients receive a compatible
Japanese error telling them to save/copy before refresh. Do not automatically retry a paid
generation after authentication succeeds.

### Conversations and costs

Add owner_user_id to new chat records and a new prefix such as chat:v2:. FastAPI verifies
ownership before loading or saving content and before counting an admitted generation.
Do not let the first presenter claim old ownerless records. Stop the legacy reader, reset
client conversation refs and let old records expire after their existing sliding TTL stops
being refreshed. Keep existing global UTC-day and user-ID counters; never flush Redis.

### Drafts and browser state

Keep the frontend origin stable. Retain old localStorage keys unchanged; new writes may use
account-scoped keys. Provide explicit local-data copy/import/export without assigning old
data silently to the first logged-in account. No cloud sync or cross-browser restoration is
promised. The current code has a save path, not a verified draft-recovery interface.

Preserve unsaved text on expiry/outage, warn before account switching, and reset account-
specific chat state. Abort/detach old streams so late chunks cannot enter another user's
editor. Pre-preparation-release tabs cannot gain new recovery UI without reloading: rely on
their existing save/copy controls and compatible error text. A 503 never means automatic logout.

## 10. Files and secrets affected

| Area | Changes in the revised approach |
|---|---|
| Next.js server additions | lib/auth.ts; database/mail modules; thin app auth routes; public JWKS route; streaming chat bridge |
| Existing auth UI | LoginForm, AuthCallback, login/callback pages, shared session hook, Navbar/workspace |
| Existing transport/state | lib/api.ts, useChatStream, local draft/profile handling and tab synchronization |
| FastAPI auth | api/auth.py becomes application JWT plus bridge verifier; retains PyJWT; no new Python mail/session engine |
| FastAPI authorization | routes/chat.py and chat/session_store.py enforce ownership; current spend limiter remains |
| Schema/import | Versioned library-generated migrations; minimal policy/audit records; isolated idempotent import tooling |
| Build/config | frontend package and lockfile; Dockerfile/compose; env examples; backend config; removal of Supabase wiring after observation |
| Docs | Approved spec, auth architecture, AGENTS/CLAUDE and domain context updated when implementation lands; preserve historical spec 038 |

Next.js SERVER secrets: BETTER_AUTH_SECRET, BETTER_AUTH_URL, AUTH_DATABASE_URL, mail API/SMTP
credentials, AUTH_BRIDGE_SECRET, auth-limit credentials/keying secrets. No NEXT_PUBLIC_ prefix
on secrets. Supabase public build args eventually disappear. Preview uses distinct database,
secrets, issuer, audience, callback origin and mail limits.

FastAPI configuration: fixed application issuer/audience/JWKS URL, allowed algorithm,
AUTH_BRIDGE_SECRET, independent AUTH_MODE and AUTH_ADMISSIONS_PAUSED. Existing AI keys,
generation limits and Redis remain there. Source status migration credentials are temporary,
never part of application runtime. Do not alter backend Vercel rewrites or the crawler.

The selected Better Auth signing/encryption secret and encrypted JWKS data must have a
documented rotation and backup procedure. Restoring the database without matching key material
may break verification; restoring old keys/sessions can also restore revoked access. Rehearse
both cases. Do not claim replacing an environment variable automatically rotates every key.

## 11. Revised delivery sequence

1. **Resolve decisions and approve the five-doc spec.** Select library/architecture, database,
   sender and session/confirmation policies. The present document is research, not implementation
   authorization. Proposed branch remains codex/self-built-magic-link; no Git action performed.
2. **Time-boxed feasibility proof.** In an isolated environment with approved dependencies,
   prove Next.js16/React19/Node22 compatibility; library schema/imported UUID; hashed links;
   consent facade and Set-Cookie; fixed session persistence; private JWT issuance; FastAPI
   issuer/audience validation; direct-backend rejection; and true Vercel SSE streaming.
3. **App integration.** Add thin wrappers, Japanese states, mail limits/provider, shared
   session state, ownership checks, draft protection and compatibility messages. Do not build
   a duplicate Python auth service. Keep old login functional during preparation.
4. **Migration and security rehearsal.** Dry-run and repeat import, status changes, database
   restore, upstream failure after token consumption, two users/tabs, and rollback. Generate
   actual results only after checks run. Audit dependency and library configuration scope.
5. **Controlled cutover.** Deploy compatible backend and frontend preparation. Pause new
   generation and public auth issuance; save pending edits; drain active requests. Freeze old
   identity changes at source where possible, take final snapshot/delta and reconcile. Activate
   the new frontend issuer and backend verifier as a matched pair. Operator auth probes while
   paused do not bypass identity validation or spend controls. Resume after successful checks.
6. **Observe and retire.** Proposed seven-day standby, with no runtime Supabase calls. Exercise
   the full new flow with Supabase blocked in test. Retire SDK, old verifier and environment
   wiring only after rollback criteria are satisfied and scoped cleanup is authorized.

Deployment modes and generation pause are independent so auth can be tested before spending
resumes. Old tokens fail with re-login guidance, never anonymous access. No bulk notification
emails are sent without explicit authorization. Public research/library/home pages stay open.

Cutover requires a verified source-side identity freeze or a reconciled final delta covering
all source account/status changes after the snapshot. Hiding the old login form is not a
freeze. If the source cannot be frozen and the delta cannot be bounded/reconciled, keep new
admissions paused; do not omit the last registrations, bans or identity changes.

The feasibility proof must be allowed to reject Better Auth if the facade, session-storage
policy, version compatibility or streaming transport requires invasive library modifications.
Return to the comparison table rather than patching around an unresolved auth boundary.

## 12. Required verification and exit criteria

All tests are PLANNED. Execute scripts, audits, builds and lint inside containers; recreate
containers before browser testing. A source review or successful build is not a live login.

| Group | Required checks |
|---|---|
| Library/version | Exact approved release, registry provenance, lockfile audit, enabled plugin inventory, real runtime compatibility |
| Token lifecycle | Wrong/expired/used token, concurrent consumption, failure after consume, fresh-link recovery, no raw token storage in verification |
| Email | Authorized real inbox, acceptance vs delivery, timeout/idempotency behavior, quotas, scanner GET/HEAD, tracking disabled |
| Facade | Raw library paths unavailable, sanitized session/verify responses, no set-auth-jwt leakage, Set-Cookie propagation, normalized path bypass tests, no-store and alternating-user cache-isolation tests |
| Session | Close/reopen, exact expiry policy, logout/revoke, banned user, cross-tab state, no cached authorization after revoke |
| Bridge/JWT | Missing/forged bridge key, bad signature/issuer/audience/subject/expiry, wrong algorithm, key rotation, direct API bypass, no browser token exposure |
| CSRF/redirect | Foreign/missing Origin, missing custom header, other content types, malicious callback paths, user-ID header injection |
| Distributed limits | Concurrent sends across instances, email/IP/global bounds, shared-IP behavior, outages fail closed; do not count on process memory |
| Migration | All-row reconciliation, normalization conflicts, pending/banned users, repeat import, stable UUID and counter continuity |
| Ownership | A/B users swapping session IDs, unknown IDs, old ownerless records, account switch during streaming |
| Drafts | Old keys retained, explicit import, save-before-refresh on older clients, expiry and outage preserve text |
| Platform | Real two-hop incremental SSE, first token, cancellation, timeout limits, cold start, fixed origin and preview isolation |
| Rollback/restore | Imported vs new-only users, latest disable/delete journal, revoked-link resurrection, matching key material, counter preservation |
| Independence | Block Supabase; new login, generate, logout all work; no SDK/env requirement in final builds |
| Regression | Public pages open; guided brief, outline confirmation, generation and editor unchanged |

Named code-review/security-review gates must be actually callable before claiming a pass.
This planning turn ran no such gates and no runtime tests. Unknown/disabled-plugin advisories
remain documented with their applicability assumptions; do not present a blanket clean bill.

## 13. Rollback, backups and maintenance

Before cutover, the new database/routes are additive and old auth remains active. After
cutover, pause admissions before switching both deployments. Use a rehearsed compatibility
release with legacy verification AND owner-checked conversations, not the original ownerless
reader. Imported users re-login through the old provider and retain UUID/counter continuity.

New-only accounts may not exist in Supabase. Default emergency policy is temporary denial
with a recovery message, not silent recreation under a different ID. Restrict rollback
admissions to the reconciled imported-ID set plus current status journal. Seamless reverse
migration is an additional design requirement if the user wants it. Independently retain
post-cutover disable/ban/delete/identity-change and revocation records; rollback must not
reactivate a blocked account. If the record cannot be verified, remain paused.

Retain new tables, local drafts, ownership records and generation counters. Old and new links
receive format-aware recovery messages; never interpret one provider's token as the other's.
Standby retention is optional and must be selected before final removal of Supabase.

After retirement, recover through a prior self-auth release, delivery recovery and tested
database restore. Invalidate restored sessions and outstanding verification records before
opening access; replay the latest status journal. Reconcile post-backup account changes and
key material. Set real recovery-point/time objectives after selecting the storage plan, not
from an assumed free-tier capability.

Plan bounded retention cleanup and a supported scheduler for auth artifacts separately from
the crawler. Validate mail bounce/suppression handling and authentication event redaction.
No routine monitor or scheduler was created by this research. Operator-driven deletion of
old projects/files/exports still requires its applicable explicit approval.

## 14. Decisions, effort and costs

| Decision to resolve | Recommended | Alternative |
|---|---|---|
| Auth ownership | Better Auth on Next.js server | SuperTokens with extra Core and FastAPI SDK; or fully custom Python |
| Database | Managed PostgreSQL, Neon candidate, direct pg adapter | Existing managed PostgreSQL; Redis-only is not recommended here |
| Mail | Resend candidate with owned sender domain | Existing authenticated SMTP |
| Session duration | Fixed seven days for first release | Longer fixed duration or separately verified rolling/absolute policy |
| Token persistence policy | Library session storage with restricted DB; hash Magic Link tokens | If all credentials must be hash-only, investigate supported alternative before selection |
| Link UX | One explicit confirmation click | Automatic redemption has scanner/account-switch tradeoffs |
| User migration | Preserve UUIDs, mandatory re-login | Recreate accounts with explicit discontinuity |
| Rollback | Short maintenance window plus optional seven-day standby | Immediate Supabase retirement, accepting self-system-only recovery |

Existing working-inbox open signup, public pages, global generation fuse and AI-coding scope
remain fixed. No password, OAuth, organization, billing or account-dashboard feature is added.

Reusing the library reduces custom security-sensitive code, but the end-to-end estimate
remains provisionally **6-10 focused engineering days**, including platform proof and migration
rehearsal. Do not claim a dramatic time saving before the proof; integration and data handling
remain. External domain/provider setup and observation are additional elapsed time.

Costs include database/backups, sending domain/mail volume, added Next.js server and streaming
execution, and Redis operations. Better Auth core being MIT does not make the infrastructure
free. No hosted Better Auth product is required by this design; no paid feature is assumed.
Confirm provider budgets, region and quotas before creating production resources.

## 15. Research scope and reproducibility

Research used official GitHub repositories, public release/security APIs, the npm registry,
version-pinned source and official docs. It did not execute upstream code. Better Auth's
release and source pin is v1.7.5; skills commit is recorded above. Public docs can drift, so
implementation must recheck these against the version actually installed.

The key sources are linked alongside each finding. Additional references:

- [Auth.js Nodemailer](https://authjs.dev/getting-started/providers/nodemailer): email-token persistence requirement.
- [SuperTokens passwordless](https://supertokens.com/docs/authentication/passwordless/introduction): links/OTP capabilities.
- [FastAPI Users README](https://github.com/fastapi-users/fastapi-users): maintenance scope and feature surface.
- [Better Auth pinned JWT source](https://github.com/better-auth/better-auth/blob/v1.7.5/packages/better-auth/src/plugins/jwt/index.ts): server getToken endpoint and disableSettingJwtHeader option.
- [Better Auth database concepts](https://better-auth.com/docs/concepts/database): schema, ID generation and supported hooks.
- [Resend domain setup](https://resend.com/docs/dashboard/domains/introduction): delivery-domain prerequisites.

The findings change the plan, not the current application. Database/provider selection and
the exact integration remain open until the spec is approved and the feasibility proof runs.
