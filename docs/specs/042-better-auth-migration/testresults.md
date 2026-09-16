# Test results — Better Auth migration

Date: 2026-09-16. Status: **partial local verification; not production-ready**. All executable analysis, installation, tests, lint and build ran in containers. Browser checks used the isolated local app via the browser tool. No real email, source export, cloud mutation or release was performed.

## Executed checks

| Check | Observed result | Boundary |
|---|---|---|
| Official registry metadata, repository/license signals and lock integrity | Approved pins and 37 newly resolved package locations checked | Provenance is not a vulnerability-free claim |
| Before/after `npm audit --json` | Identical vulnerability objects: 9 affected packages, no introduced npm finding | Existing risks remain below |
| `node --experimental-strip-types --test auth-tests/library-proof.mjs auth-tests/limits-proof.mjs auth-tests/migration-proof.mjs` | 31 Node test records pass, 0 fail; 29 leaf cases | Real isolated PostgreSQL/Redis, captured mail and injected upstream transport |
| `node --test auth-tests/export-proof.mjs auth-tests/migration-proof.mjs` after encrypted export changes | 14 Node test records pass, 0 fail; 12 leaf cases | Fixture source schema, no live Supabase read |
| `docker exec tcw-auth042-web node --test /app/auth-tests/http-proof.mjs` | 6 Node test records pass, 0 fail; 5 leaf cases | Actual local Next routes, no external delivery |
| Latest `library-proof.mjs` | 24 Node records pass, including parent; 23 leaf cases | Includes four-process one-token race, sibling links, alternating facade users, upstream errors and timeout/abort |
| `runtime-proof.mjs` | 9 Node records pass, including parent; 8 leaf cases | Production runtime with real isolated Redis and intercepted provider transport; four separate processes share the cap |
| `recovery-proof.mjs` | 6 Node records pass, including parent; 5 leaf cases | PostgreSQL database copy plus separate encrypted local state; not Neon point-in-time restore |
| Backend `python -m unittest discover -s tests -p test_auth_migration.py -v` | Latest 18 tests pass, including fresh-process Redis read, HTTP credential bypass, corrupt records and write outages | Signed local JWTs; HTTP JWKS transport mocked |
| Existing guided steps / OpenAI provider / tool-facts standalone suites | 12 / 4 / 6 pass | No paid model request; regressions use existing fixture methods |
| Frontend `npm run build` | Production build passes after save/reload fix; all six explicit API routes present | Linux Node 22; no cloud deployment |
| Additional Node 24.21.0 lifecycle/runtime/recovery suites | 39 records including 3 parents pass; 36 leaf cases, 0 failures | Matches live frontend project major version; same approved dependencies and isolated stores |
| Additional Node 24.21.0 production build | Compilation, TypeScript and route generation pass | Copied container workspace, no secrets/production calls and no local server replacement |
| TypeScript and focused ESLint | Pass for new auth tools/tests/server/client modules | Full touched-file lint is not green; see baseline below |
| Compose YAML parse and runtime env assertions | Pass in existing backend container | No local real-service startup or production env mutation |
| Anonymous local HTTP public-route probes | `/`, `/research`, `/slide`, `/library` return 200 without Cookie | Does not prove live library storage availability |
| `git diff --check` | Pass | Read-only check; no Git mutations |

The source-export tests additionally prove authenticated-encryption round trip, wrong-key/tampered-ciphertext rejection, mode 0600, refusal to overwrite, unsupported-identity quarantine and deleted tombstones for missing prior identities.

The expanded runtime proof observes a lower global cap of 3 under 40 parallel requests and across four processes, the hard ceiling of 200 despite a configured 500, hourly email/IP limits, cooldown, generic account responses, and unavailable Redis/provider responses. The hourly email fixture advances admission by resetting only the cooldown test counter; it does not claim to wait real hours. It verifies canonical fragment URLs and the server-derived idempotency key. An intercepted provider request actually waits for the 10-second abort deadline, with exactly one attempt. These checks do not prove real Resend receipt or provider-side idempotency processing.

The restore proof copies a populated isolated database, then restricts a source identity and adds another identity after the copy. A separately encrypted current-state file restores the new identity, applies the restriction, suppresses absent identities and expires all restored sessions/links. Missing/stale/wrong-origin state, wrong encryption key, mismatched signing secret, mapping collisions and newer/conflicting target import metadata are rejected. A conflict after an earlier valid insertion rolls the transaction back. Dry-run leaves persistent data unchanged. Continuous independent journal maintenance, its freshness source, actual Neon restoration and cloud admission controls remain unimplemented or unverified.

## Browser evidence

At `http://localhost:3420`, two synthetic `@example.com` identities exercised request → local fixture inbox → confirmation → workspace. Opening the link cleared the fragment and displayed an explicit sign-in button plus account-switch warning. No session was created by merely opening the page. After confirmation the workspace and onboarding appeared.

Account A entered and saved a draft, then logged out. The same mounted editor retained the exact text, copy/save controls and recovery banner. Signing in as B in another tab did not replace A's editor or enable it under B; B's new workspace had an empty draft list. The save/reload button was found to reload without saving, corrected, rebuilt, and the web process restarted. B then entered an unsaved draft, logged out, used save/reload, signed in again, opened the saved-draft list and loaded the exact text successfully.

The browser refused the isolated legacy-storage fixture URL with `ERR_BLOCKED_BY_CLIENT`. No alternate mechanism was used to bypass the block. Old-storage import/export and independent browser-level rejection of stale chunks remain unverified. `auth-tests/legacy-fixture.html` is a synthetic test fixture only; it is not an application route. Cross-browser and real-mail-client checks are also pending.

In a subsequent browser run, `fixture-transport.mjs` used an external local scenario file to delay the fixture analysis stream by 15 seconds. Logout while the UI displayed active analysis stopped the loading state, retained the exact draft, and allowed further editing and saving. A second run confirmed another account directly from its prepared login-confirmation page while analysis was active, without logging out first. The original editor retained its frozen owner/recovery banner and could save; the new account's editor and saved-draft list stayed empty. This demonstrates end-to-end cancellation and draft/account preservation. The fixture cancels its delayed output when disconnected, so these observations do not independently prove that the client rejects a deliberately delivered post-cancellation stale chunk.

The same browser exercised injected backend 401 and 503 responses before stream start, with the expected Japanese messages and unchanged editable draft. Injecting an auth Redis 503 produced the unavailable-session banner while preserving save/edit access. After editing and saving during that outage, restoring normal transport, refreshing authentication, reloading the page and selecting the saved draft restored the exact text including the outage-time addition. These are pre-stream HTTP rejection and auth-outage tests; no mid-stream HTTP status change is claimed. The local fixture was returned to normal afterward. No real mail or model request was made.

## Acceptance matrix

| Criterion | Status | Evidence / remaining work |
|---|---|---|
| T1 | PASS locally | Pinned schema generated/applied, constraints exercised, versioned dry-run/repeat/checksum behavior, provenance/audit |
| T2 | PASS locally | Imported UUID, hashed verification, sanitized response, persistent fixed seven-day sessions and Cookie policy |
| T3 | PASS locally | Same-token request and four-process races yield one winner; sibling links are individually single-use. Expired/wrong/reused links and disabled-after-consume refusal require a fresh link |
| T4 | PASS locally | Method matrix; 19 library/encoded/trailing paths × GET/POST; four mutation routes × eight browser-guard vectors; six hostile redirects; scanner GET/HEAD never consume |
| T5 | PASS locally | A/B/A/B facade verify/session requests, no-store/sanitized responses, multiple Cookie propagation, expiry, durable logout and storage fault injection pass; live CDN behavior belongs to T17 |
| T6 | PASS locally | Shared multi-process budgets, email/IP/global caps, cooldown, spoofed forwarding, outage, canonical idempotency header and actual deadline/no-resend behavior pass with intercepted provider transport |
| T7 | PARTIAL | Authorized Tokyo sender domain is Verified; exact DKIM/SPF/MX resolve on authoritative DNS; tracking not configured. Real authorized inbox, API acceptance/receipt and mail-client fragment checks remain pending |
| T8 | PASS locally | Strict signed claims/algorithm/signature/bridge, pause, outage, cooldown and rotation pass; FastAPI HTTP client proves identity headers cannot bypass both credentials |
| T9 | PASS locally | A/B read/save/TTL rejection, fresh-process reads, admission ordering, unknown/legacy IDs, malformed/missing fields, read/write outages and ownership-change-before-save pass |
| T10 | PASS locally | Reconstructed headers, fixed destination, fresh owner/status checks, incremental chunks, browser cancellation, upstream 302/401/403/404/429/500/503 and timeout without automatic retry pass |
| T11 | PARTIAL | Local same-origin login/logout, two-tab direct account switch during active analysis, session persistence on reload and tab close/reopen, plus HTTP replay/scanner tests pass; cross-browser/full-browser restart/storage leakage and real backend bypass checks pending |
| T12 | PARTIAL | Logout/direct account switch during active analysis, frozen-owner saving, empty new-account drafts, pre-stream 401/503, auth-service outage and exact save/reload recovery observed. Supplemental client unit proof detects delivered stale-event/token rejection with mutation controls. Legacy fixture blocked; legacy import/export and actual-browser delivered-stale-chunk coverage remain pending |
| T13 | PARTIAL | Build, public HTTP pages, existing guided/backend regressions pass. Complete guided UI workflows and full lint remain open |
| T14 | PARTIAL | Fixture IDs/status/dry-run/idempotency/conflicts/monotonic delta/encrypted export pass. Restored healthy source aggregate finds two verified users and no counted compatibility conflicts; encrypted real-source reconciliation, new-only cutover inventory and actual counter continuity pending |
| T15 | PARTIAL | Local DB-copy restore core passes with independent encrypted fixture state, post-backup identities/status, credential expiry and key checks. Persistent external journal, independently maintained freshness and actual Neon restore remain pending |
| T16 | PENDING | Restricted legacy rollback implementation and rehearsal, including unavailable journal and new-only users |
| T17 | PENDING | Authorized Vercel release, first build logs, real two-hop streaming/cancellation/timeouts |
| T18 | PENDING | Maintenance/source freeze or final delta, matched releases, operator checks/resumption |
| T19 | PENDING | Separately authorized cleanup and final release with Supabase networking/settings absent |

## Review and residual risks

Named `/code-review` and `/security-review` tools were searched again and are unavailable. Neither is marked passed. Independent focused review found and led to fixes for false-success logout, stale-import reactivation, hydration-dependent switch warnings and a legacy bearer/account race. Browser review found the save/reload mismatch. The review did not certify operational recovery or release readiness.

The second checkpoint also fixed incomplete persisted-chat schema acceptance and restore watermark/mapping validation. Focused independent review rechecked the restore fixes and reported no remaining material issue within that review scope; it did not rerun tests or certify the full system. The expanded focused ESLint and all 12 guided-step regressions passed after these edits.

The third checkpoint found that the bridge's generic 429 handling changed the daily-fuse message to an auth cooldown and attached Retry-After 60. A new assertion failed on that incorrect message before the fix. After the fix, all 23 lifecycle leaf cases pass, including daily-limit text, absence of the misleading retry header and unchanged auth cooldown text/header. Focused ESLint and a fresh isolated production build/TypeScript check pass; independent read-only review found no actionable issue in this narrow change. The initial copied-workspace build failed from relocating dependencies to /deps; mounting the same approved volume directly under /app/node_modules corrected setup. This build did not restart the running local web fixture or deploy the change.

The subsequent browser-proof change only extends the test transport, leaving production modules untouched. Focused ESLint passed. The existing local web container was restarted to load the fixture scenarios; its previous application build was retained. Independent review found no fixture isolation/mail/secret-leakage defect and narrowed the evidence as described above. No new production-build pass is inferred from a fixture restart.

Live CLI grounding found the frontend project configured for Node 24.x and its current deployment functions in iad1, while the backend is in hnd1. The additional Node 24 checks above use the official `node:24-slim` image, observed as Node 24.21.0 with digest `sha256:2fe369e969550cde8e867afc3fe370b260140cab4a23d467074295b42163d553`. They close the local runtime-major gap but do not satisfy T17 platform verification. Existing Vercel releases and configuration were inspected read-only; no new deployment was made. Source account readiness and the separately authorized restoration are tracked in operations.md.

The unchanged npm baseline contains **1 critical, 6 high, 1 moderate and 1 low affected packages**: `next`, `sharp`, `postcss`, `nanoid`, `baseline-browser-mapping`, `brace-expansion`, `browserslist`, `js-yaml`, `@babel/core`. Existing framework/image/RSC paths require remediation or an explicitly resolved release risk; Linux does not make every advisory irrelevant. Better Auth's organization/password advisory surface is not enabled here; that is a configuration-specific assessment, not a general security guarantee. No unapproved dependency upgrade was performed. Raw local audit/provenance artifacts are under `/tmp/tcw-auth042/` and are ephemeral, not a durable CI record.

Focused lint passes. Expanding to all touched pre-existing workspace/profile code reports three existing `react-hooks/set-state-in-effect` violations, confirmed against the original checkout. They are not reported as newly introduced or silently counted as a full lint pass.

The preparation Supabase mode retains owner enforcement but is not yet a safe operational rollback because the latest-status journal/imported allowlist gate is unfinished. Existing whole-document same-owner chat writes remain last-writer-wins. Local admission conservatively shares an unresolved-IP bucket outside Vercel; deployment must validate the platform's actual trusted forwarding behavior. No production cutover should occur on the strength of this report.

Conditional security maintenance is documented in `security-remediation.md`; T20 remains pending approval and execution. Live candidate registry metadata was inspected, but no candidate lockfile, installation, audit improvement or regression pass is claimed. The registry helper's initial module-mode failure and correction are disposed in `retrospect.md`.

## Supplemental client race proof

`node --test auth-tests/client-race-proof.mjs` passed all nine cases in the Node 24 container with the existing approved dependency volume. Focused ESLint passed. The harness transpiles the actual `useChatStream.ts` and `sse.ts`, replacing React hooks with a deterministic scheduler and chat transport with controllable promises/streams. It uses no real account, email, network backend or new dependency.

Observed cases: late response headers preserve an existing draft; post-cancellation source/error/brief/phase events leave state unchanged; late transport rejection preserves recovery state; queued output does not flush after auth loss; old tokens cannot contaminate a concurrently active fresh request; obsolete failures cannot stop a fresh request after relogin; unmount prevents further state writes. Two negative controls remove the response guards only from the in-memory test copy: one exposes the stale error, and the overlapping-stream control produces `STALEFresh` rather than the guarded `Fresh` result.

Initial review found that injecting a stale token with all flush timers stopped could hide an incorrect queue write. The overlapping-request case and its targeted negative control close that unit-test gap. Independent read-only follow-up review reported no further actionable issue in this narrow change and did not rerun the tests. The first lint attempt flagged hook naming at the simulated runner entry; explicit invocation of the transpiled export corrected the harness, and tests/lint were rerun successfully.

This is client function/state evidence under simulated hooks, not actual React commit scheduling, editor persistence, cross-browser behavior or a browser-delivered post-cancellation event. T12 stays partial. Production modules and the running browser application were unchanged; no additional production build or browser pass is inferred.

## Browser tab close/reopen

In the existing isolated in-app browser, opened `/workspace` with the retained test session, saved a draft through the real Save button, observed the account-scoped save acknowledgement, closed that test tab and opened a new `/workspace` tab. The new tab displayed Logout and the authenticated workflow selector without requesting a new magic link. Opening the saved-draft list and selecting the entry restored this exact editor text:

```markdown
# Codex の検証手順

タブを閉じても、この下書きを同じアカウントで開けることを確認します。
```

This verifies session and account-scoped saved-draft continuity across tab closure in the same browser profile. The browser process was not exited, so complete browser shutdown/restart and cross-browser confirmation remain unverified. No source identity, real email or production state was touched. The fixture continues serving its previously built application artifact; no claim about a newly deployed artifact is made.

## Security upgrade and independent journal checkpoint

Security maintenance is locally verified as detailed in security-remediation.md: audit zero versus nine baseline advisories, 65 automatic test entries, six real-HTTP entries, build/TypeScript, focused lint and browser regression on the upgraded service. Original proof environment remains intact; production unchanged.

The independent journal now has an internal bounded immutable ciphertext endpoint, AES-GCM envelopes, reverse-revision head discovery, predecessor binding, nonblocking/shared PostgreSQL locks, a versioned database cursor, runtime verify/logout/session integration, journaled CLI imports and maintenance tools. Nine real-PostgreSQL protocol/facade cases plus their parent and one transport case pass (11 reported entries). Cases include withheld login cookies after publication failure, safe invalid-link rejection, identical-directory old-source rejection after restore, source-unavailable restore, restored tombstones, cursor rollback after logout, concurrent readers/writers, changed ciphertext and lost upload responses. Four backend journal boundary cases plus 18 prior auth/ownership cases pass (22 total). Focused lint passes.

Actual standalone Node 24/Next 16.3.5 on port 3440, with separate database, persistent encrypted local object fixture and initialized journal, passes six reported HTTP entries. This exercises runtime wiring and private Cookie responses; the object transport here is a local fixture, not live R2. Production build/TypeScript passed after binding the validated token before the verification closure. Compose YAML and frontend region JSON parse in the container. No new journal-browser interaction beyond opening its login page is claimed; the security-only browser regression is recorded separately.

Real Neon resource configuration passed: dedicated Free project in Singapore, production-only Vercel connection, authorized TLSv1.3 peer, versioned schema dry-run/apply/read-back, zero users/sessions. This does not satisfy source import, production journal, actual restore, restricted rollback or real-mail criteria. Pending journal paths are recorded in operations.md. User now requests stopping after Neon configuration and testing real email themselves; commit is conditional on successful user testing, push unapproved.
