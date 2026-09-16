# Operations — Better Auth migration

Status: local implementation and partial verification, 2026-09-16. This is a preparation runbook, not evidence of production readiness or authorization to switch production.

Latest release checkpoint: the user explicitly authorized commit, push and deployment. [release.md](release.md) records the default-Supabase compatibility release; Better Auth activation remains deferred because production credentials, import and recovery readiness are incomplete. This supersedes older Git-authorization notes below.

Latest checkpoint supersedes earlier readiness notes: dedicated Free Neon `tech-content-auth` is configured in Singapore, connected only to frontend production, with three schema migrations applied and no users imported. See cloud-readiness.md. User requested stopping after Neon setup and will test real mail themselves. Commit is conditionally authorized after successful user testing; push still awaits confirmation. Production auth and deployments are unchanged.

Journal tools now exist: `journal-admin.mjs` supports inspect, initialize, exact pending-operation resolution, status changes and isolated restore. Runtime verification and logout require a completed independent journal; session admission checks directory and cursor continuity. Import apply now requires paused admissions and an initialized journal as well as the precutover phase. Initialize with `--operation=initialize --apply` only with `AUTH_ADMISSIONS_PAUSED=true` and `AUTH_JOURNAL_MAINTENANCE=true`; otherwise inspect/dry-run. Use Node 24 and the direct database connection for schema/admin work. Production journal has not been initialized.

Pending operational gaps: a publication failure before its cursor binds, or during restore before target activation, currently remains safely blocked and needs a separately reviewed recovery path. Target/source address checks reject the same normalized Neon endpoint/database, including pooler aliases; cloud branch identity and paused/drained deployments still require operational verification. No real R2 transport, Neon restore or restricted legacy rollback pass is claimed.

## Service readiness

The approved sender is `login@auth.jacksen-ng.com`. The existing application origin stays unchanged. Authenticated Chrome access to Supabase, Resend and Spaceship was confirmed after the user reported login on 2026-09-16. Spaceship uses `launch1.spaceship.net` and `launch2.spaceship.net`. With the user's subsequent explicit approval, three sender records were added alongside the 13 existing records. Resend reports the domain Verified; real delivery remains pending. See `cloud-readiness.md` for the exact scope and evidence.

Vercel CLI is authenticated as `jacksen-ng` and lists a Neon integration. One existing database belongs to another project and another is unattached. Neither has been reused or modified. Create/select a dedicated authentication database only after its project, region and free-plan/billing scope are resolved. Keep production, preview and local proof databases separate.

In Resend, add the approved subdomain and obtain its exact account-specific DNS records. Add only the required DKIM, SPF and return-path MX records in Spaceship. Preserve root MX, nameservers and existing TXT records. Inspect domain verification and disable open/click tracking; verify fragment preservation using an authorized real inbox. Domain verification, API acceptance and actual receipt are three separate checks. See [Resend tracking documentation](https://resend.com/docs/dashboard/domains/tracking).

### Live CLI readiness inspection, 2026-09-16

| Surface | Read-only observation | Consequence |
|---|---|---|
| Frontend project | `tech-content-frontend`, root `frontend`, Node 24.x; latest production deployment `dpl_Cu4xQciGM7Tp1NnkaddMgX2Ph2vB`, functions listed in `iad1` | Node 24 verification added; do not assume frontend runs in Tokyo |
| Backend project | `tech-content-backend`, root `backend`, FastAPI; latest production deployment `dpl_81XZkPz3eP49hcyGr3xTckLnc3rR`, function in `hnd1` | Database region and two-hop latency need an explicit deployment decision |
| Stable aliases | `https://tech-content-frontend.vercel.app` and `https://tech-content-backend.vercel.app` | Keep current public origin; these are existing releases, not spec 042 deployments |
| Frontend production env | Only the existing `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` listed | New server auth settings are not configured |
| Backend production env | Existing Supabase URL, generation cap, AI/storage/Redis keys listed; no new auth mode/issuer/audience/bridge settings | Matched deployment configuration remains pending; values were not retrieved |
| Neon | No marketplace resource connected to the frontend; `create-react-app-postgres` is Available, Free and unattached | Existing resource has not been selected, connected or inspected for data; dedicated target remains unresolved |
| Supabase source | Initially `INACTIVE`; authorized Resume progressed through `COMING_UP` and `RESTORING` to CLI `ACTIVE_HEALTHY`, with dashboard restoration-complete and Healthy confirmation | Restoration is complete. Read-only aggregate inventory found two verified users; actual encrypted export/final reconciliation remain pending |
| Local real-service settings | Root `.env` lacks `AUTH_SOURCE_DATABASE_URL`, `AUTH_DATABASE_URL`, `BETTER_AUTH_SECRET`, `RESEND_API_KEY`, `AUTH_IMPORT_KEY` | Metadata access is not a usable direct database export connection; no secret values printed |

The user authorized restoration of that same Supabase project with no payment or user modifications. Restoration was submitted once through the authenticated dashboard's Resume confirmation, and completion was verified in both dashboard and CLI. The separate CLI credential preflight (session 32806) returned its earlier read-only observation (`INACTIVE`, `free`) and exited; it did not submit a restore. Its old observation must not override the newer healthy state.

Resend's authenticated Usage page reports Transactional Free, 3,000 emails/month, 100/day, three included domains, zero usage at inspection and disabled paid overages. The created domain is `auth.jacksen-ng.com`, Tokyo (`ap-northeast-1`), return path `send`, without a tracking subdomain. Use `AUTH_MAIL_DAILY_LIMIT=100` for this account, within the approved `min(200, configured provider budget)` policy; both environment examples now use 100. Provider monthly exhaustion remains a delivery failure, never permission for a paid upgrade.

The user explicitly approved free domain creation and the limited DKIM/SPF/return-path DNS writes, with no real email. Those three records are saved and resolve from the authoritative DNS server. Existing root website, other mail/DKIM, DMARC and nameserver records were preserved. The created domain's Configuration page offers Enable tracking metrics / Configure with no tracking subdomain: tracking is not configured, consistent with Resend's documented default of disabled open/click tracking. Receiving remains disabled. No API credential or real mail has been created.

## Environment ownership

| Setting | Frontend server | Backend | Notes |
|---|---|---|---|
| `AUTH_MODE` | yes | yes | Preparation default `supabase`; switch the matched pair to `better-auth` only during approved cutover |
| `AUTH_ADMISSIONS_PAUSED` | yes | yes | `true` prevents auth issuance/generation; editor copy/save stays available |
| `BETTER_AUTH_URL` | yes | no | Exact canonical browser origin, no trailing slash/path; HTTPS in production |
| `BETTER_AUTH_SECRET` | yes | no | Independent random secret, at least 32 characters; retain securely for recovery |
| `AUTH_DATABASE_URL` | yes | no | Dedicated Neon pooled runtime connection; CLI migrations can use a dedicated direct connection |
| `AUTH_JOURNAL_ENVIRONMENT` | yes | yes | Matching production/preview/test namespace, also bound to canonical origin |
| `AUTH_JOURNAL_KEY` | yes | no | Independent random 32-byte base64 AES-GCM key; retain separately |
| `AUTH_JOURNAL_TRANSPORT_SECRET` | yes | yes | Independent minimum-32-character secret for fixed ciphertext transport |
| `AUTH_JWT_ISSUER` | no | yes | Exactly `BETTER_AUTH_URL` |
| `AUTH_JWT_AUDIENCE` | yes | yes | Identical explicit backend audience |
| `AUTH_JWKS_URL` | no | yes | Fixed frontend `/api/auth/jwks` URL |
| `AUTH_BRIDGE_SECRET` | yes | yes | Independent random shared secret, at least 32 characters |
| `AUTH_BACKEND_URL` | yes | no | Fixed backend origin; Compose uses `http://backend:8000` |
| `AUTH_REDIS_REST_URL`, `AUTH_REDIS_REST_TOKEN` | yes | no | Server-only Upstash REST credentials for auth admission; never browser variables |
| `AUTH_MAIL_FROM` | yes | no | `login@auth.jacksen-ng.com`, after domain verification |
| `AUTH_MAIL_DAILY_LIMIT` | yes | no | Required positive integer; actual ceiling is min(configured value, 200) |
| `RESEND_API_KEY` | yes | no | Restrict to sending for the approved domain when available |

Generation Redis, AI credentials, rate-limit values and namespaces remain on the backend. Preserve the existing global daily fuse and disabled per-user cap. Public library calls retain `NEXT_PUBLIC_API_URL`. Legacy public Supabase configuration remains available only for preparation/compatibility; no Supabase service-role secret is an application runtime dependency.

Root `.env.example` and `frontend/.env.local.example` contain placeholders. Compose explicitly supplies the auth server settings to the frontend at runtime and uses root `.env` for the backend. Do not pass auth secrets as Docker build arguments or `NEXT_PUBLIC_*`. Local canonical issuer is `http://localhost:3000`; backend JWKS URL is `http://frontend:3000/api/auth/jwks`. Missing required new-auth settings refuse requests. Recreate services after runtime/build changes.

## Versioned schema and encrypted inventory

Run tooling inside a Node 24 container with the approved frontend dependencies. Supply secrets with an untracked mounted environment file, never shell literals or chat. Put encrypted artifacts in a restricted directory outside this repository. Use a separate random 32-byte base64 `AUTH_IMPORT_KEY`; retain it separately from encrypted artifacts and the database secret.

The following commands are container commands from `/app` (the mounted frontend directory):

```sh
node auth-tools/migrate.mjs
node auth-tools/migrate.mjs --apply
node auth-tools/journal-admin.mjs --operation=initialize
node auth-tools/journal-admin.mjs --operation=initialize --apply
node auth-tools/source-export.mjs --output=/secure/initial.enc
node auth-tools/identity-import.mjs --input=/secure/initial.enc
node auth-tools/identity-import.mjs --input=/secure/initial.enc --apply
node auth-tools/source-export.mjs --previous=/secure/initial.enc --output=/secure/final.enc
node auth-tools/identity-import.mjs --input=/secure/final.enc
node auth-tools/identity-import.mjs --input=/secure/final.enc --apply
```

These are instructions, not commands already executed against real accounts. Migration/import default to dry-run; import apply additionally requires `AUTH_IMPORT_PHASE=precutover`, paused admissions and an initialized journal. Journal initialization apply requires explicit paused maintenance and configured independent secrets. Export needs temporary `AUTH_SOURCE_DATABASE_URL` with permission to read the minimal `auth.users` fields and `auth.identities.provider`. It uses one repeatable-read, read-only snapshot, retrieves no passwords or tokens, encrypts directly in memory and refuses to overwrite an output file. Remote tooling connections enforce certificate validation.

Source shape is grounded in [Supabase user management](https://supabase.com/docs/guides/auth/managing-user-data) and [user fields](https://supabase.com/docs/guides/auth/users); confirm the actual source schema before using the tool. Unsupported identities, ambiguous email normalization and collisions quarantine the whole batch for review. Hard-deleted identities present in the previous encrypted inventory produce deleted tombstones; missing records are never silently treated as active. An initial snapshot alone cannot recover historical deletions already absent from the source.

The importer preserves UUIDs and verification/status fields without importing sessions or passwords. It rejects target conflicts, local changes since import, stale snapshots and same-time conflicting snapshots. Transactions make the batch all-or-nothing. Applied schema checksums cannot silently change. Reports contain counts and row/reason references, not email addresses or tokens. A source freeze or reconciled final delta is still required; a snapshot does not freeze future registrations or bans.

## Local proof environment

The local proof uses isolated PostgreSQL and Redis containers on `tcw-auth042`, plus Next.js on loopback port 3420 and a fixture inbox on loopback port 3421. It uses only dummy credentials and `@example.com` identities. `auth-tests/fixture-transport.mjs` requires `AUTH_PROOF_FIXTURE=1` and the exact isolated database host. It captures email locally and substitutes a timed backend stream; it must never be loaded in production.

For browser fault injection, the fixture reads `/evidence/browser-scenario`: `normal`, `slow` (15-second delayed output), `backend-401`, `backend-503`, or `redis-503`. This file is outside the repository and contains no credentials. Restart the isolated web process after changing the preloader code; scenario changes are read per request. Always return the scenario to `normal` after verification. Backend status scenarios reject before streaming; delayed-output cancellation does not independently test stale-client-callback suppression.

Container test entry points:

```sh
node --experimental-strip-types --test auth-tests/library-proof.mjs auth-tests/limits-proof.mjs auth-tests/migration-proof.mjs auth-tests/export-proof.mjs auth-tests/runtime-proof.mjs auth-tests/recovery-proof.mjs
node --test auth-tests/http-proof.mjs
node --test auth-tests/client-race-proof.mjs
```

The first command needs `AUTH_TEST_DATABASE_URL` pointing to `tcw-auth042-postgres` and `AUTH_TEST_REDIS_HOST=tcw-auth042-redis`. It creates uniquely named isolated databases. The HTTP test runs inside the web fixture container with `/evidence/outbox` mounted and exercises the actual Next server. No test success proves Resend receipt, live Supabase export, Neon recovery or Vercel streaming.

The client-race command runs in the Node 24 container with the approved TypeScript dependency and no service credentials. It executes the actual hook/SSE modules using simulated hooks and controlled non-aborting streams, including guard-removal negative controls. It is supplemental unit evidence, not a replacement for the remaining browser scenarios.

## Release blockers and recovery prerequisites

Before any production release, complete the remaining criteria in `testing.md`, including real mail, platform probes, independent status/revocation journaling and restore/rollback rehearsals. Current preparation-mode Supabase support is **not** yet a complete rollback mechanism: it does not enforce the reconciled imported-ID allowlist/latest status journal. Keep admissions paused if a rollback cannot prove current status. Do not point traffic at a restored database merely because its schema and connection work.

A recovery exercise must use an isolated restored database, matching secret/signing-key material, invalidated restored sessions/links, and an independently retained journal covering post-backup status changes. Test both an unavailable journal and an account disabled after backup. Reconcile new-only accounts separately.

`auth-tools/recovery.mjs` now provides a storage-independent capture/reconcile core. Capture reads minimal identity and import metadata in a consistent read-only snapshot. Reconcile defaults to dry-run and requires a canonical application origin and an independently established minimum snapshot time. Apply additionally requires the isolated-restore phase and a paused-admissions assertion. It validates mappings and target freshness, reconciles identities transactionally and expires every restored session and link. The assertion does not pause cloud services or prove the supplied freshness cutoff is authoritative.

This core passed a local PostgreSQL database-copy exercise using separately encrypted fixture state. The user selected an independent encrypted prefix in existing R2 on 2026-09-16; journal integration is now authorized and in progress. It has no completed operational CLI or cloud pause integration yet. Do not treat a snapshot inside the restored database, or an arbitrary timestamp supplied by an operator, as proof of current revocation status. Actual Neon restore and persistent journal failure/replay tests remain release prerequisites.

The approved local security update resolved the nine baseline advisories; the current npm audit reports zero. See security-remediation.md for exact provenance and regression evidence. Named code/security-review tools are unavailable; focused review is evidence, not a substitute claim that those gates passed.

No paid resources, real mail, source export, cloud environment-variable changes, release, Git mutation, service deletion or production cutover has been performed. The separately authorized Supabase restoration and limited Resend/DNS preparation are complete as recorded above. Retention deadlines and later cleanup require a concrete operator decision.

Latest source-access checkpoint: the existing credential preflight (session 32806) still awaits macOS Keychain access. Opening the exact source project's dashboard URL in the in-app browser redirected to Supabase sign-in. Neither observation establishes successful restoration; no restore request has been sent. Continue with the existing preflight or an authenticated dashboard, preserving the exact-project/no-payment/no-user-edit authorization.

## Earlier blocked checkpoint — user access and decisions

The same access/decision prerequisites have remained unresolved across more than three consecutive goal turns. The intervening turns added client-race and tab-reopen evidence; those advances do not resolve the prerequisites below. The latest poll confirms credential preflight session 32806 is still live, not failed or completed. Do not restart it or assume the restore was submitted. This checkpoint pauses autonomous goal continuation; it does not mark the migration implemented or cancel the read-only preflight.

| Required input | Work it unlocks |
|---|---|
| Complete the existing macOS Keychain prompt or authenticated Supabase dashboard access | Execute the already-authorized free restoration of the exact source project, verify health, then establish read-only source inventory access |
| Confirm authenticated Resend and Spaceship access | Inspect sender-domain setup and exact DNS requirements; prepare the concrete external configuration and real-mail verification steps |
| Choose independent encrypted recovery-state storage: R2 location or operator-managed local file | Finish journal integration, authoritative freshness handling and the dependent restricted rollback procedure |
| Answer the conditional dependency-maintenance approval already presented | Resolve and verify the proposed security update in isolation, then rerun the required affected checks |

Do not substitute repeated local fixture checks for these missing operational inputs. T7 and T11–T20 retain their recorded partial/pending states, including browser regressions, real source reconciliation, actual recovery/rollback, release and cleanup. Git/production/cleanup authorization has not been granted and must not be requested as if the candidate were already release-ready. Resume the relevant branch of work when its input arrives; preserve the full original migration objective.

The subsequent user login report and authenticated browser inspection resolve the account-login rows of this earlier checkpoint. Current restoration and sender configuration state are recorded at the top of this document. The user subsequently selected R2 recovery storage and approved local security upgrading and continuation toward production. Those two decision rows are resolved. The dedicated Neon target and release verification remain unfinished. Commit and push explicitly await the user's later review and confirmation; do not bypass that checkpoint through a direct deployment.
