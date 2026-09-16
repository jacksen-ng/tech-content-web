# Retrospect — local implementation checkpoint

Date: 2026-09-16. The approved migration remains partially implemented and verified. This checkpoint closes processing of the findings below, not the migration goal or release gates.

| Queued finding | Disposition |
|---|---|
| JWT fixture omitted required issuer | Expected contract corrected; lifecycle proof passes. L-026 records fixture grounding. |
| Library logout swallowed persistent failures | Durable revocation postcondition added; read/delete fault injection passes. L-023. |
| Redis integration started before dependency readiness | Waited for readiness and reran successfully; later 14-test backend suite passes. L-027. |
| Old source snapshot could overwrite newer status | Monotonic watermarks, including unchanged rows, added; stale-reactivation test passes. L-024. |
| Warning hydration race and legacy bearer/account race | Warning unconditional; exact bearer session bound to frozen owner. L-028 and L-025. |
| Local-status fixture was intercepted by stale-snapshot guard | Timestamp advanced to isolate intended conflict; exact rejection asserted and suite passes. L-026, same fixture-maintenance incident, not an additional hit. |
| Save/reload skipped save | Successful save now precedes reload; exact draft recovery observed after relogin. L-029. Save-failure browser injection remains unverified. |
| Browser blocked legacy fixture | Access block respected; no bypass, no pass claimed. Existing L-006/L-017 verification discipline was followed, so no new implementation-failure lesson or hit is invented. T12 remains partial in testresults. |
| Processed findings were retained because migration was unfinished | Findings mapped here; processed queue cleared. L-030. Pending work stays in testing/testresults/operations and the active goal. |

The named review tools remain unavailable. No production release, rollback, restore or cleanup is claimed. No fallback execution was needed for the corrected local findings; recovery/rollback prerequisites and their unexecuted status remain explicit in `fallback.md` and `operations.md`.

Canonical lessons: `.agents/skills/harness-engineering/LESSONS.md`. Newly recorded lessons are single observed incidents; the earlier L-023–L-025 entries are reused without double-counting. Portable workflow rules are also recorded in local global auto-memory. No Git operation or change to an always-on approval rule is implied.

## Second local checkpoint — expanded boundary and restore tests

| Queued finding | Disposition |
|---|---|
| Missing mandatory chat fields were accepted as defaults | Required v2 fields now fail closed; corrupt-record tests assert exact byte preservation. L-031. |
| First fix still classified JSON arrays as foreign-owner 404 | Atomic Lua owner-shape validation now returns unavailable before ownership comparison. Same L-031 incident, not a second hit. The backend suite passes all 18 tests. |
| Runtime fixture used Next.js-reserved variable name `module` | Renamed to `authRuntimeModule`; focused ESLint rerun passed. Mechanical tooling correction; no new general lesson claimed. |
| Restore replay omitted newer-watermark and reverse-mapping guards | Monotonic/hash checks added before writes; inconsistent source/user mapping rejected. Negative replay tests pass. L-024 second independent occurrence and L-031 persisted-contract validation. |
| UUID sorting made conflict fixture nondeterministic | Fixture targets the imported ID explicitly and proves rollback of an earlier valid insertion. L-026 second independent occurrence. |

Latest results: 23 lifecycle leaf cases, 8 runtime admission/mail leaf cases, 5 local recovery leaf cases, 18 backend authentication/ownership tests and 12 guided-step regressions pass. The isolated recovery uses a PostgreSQL database copy and a separately encrypted local state file; it is not a Neon restore or a continuously maintained external journal. No live release or rollback was performed.

L-024 and L-026 reached two observed occurrences. Proposed promotion: add freshness/mapping checks to every import/restore review and explicit-identity selection to randomized-fixture review. This proposal does not change `CLAUDE.md` or hooks without user agreement. The canonical file remains below its 30-active-entry cap. Portable lessons were updated. All five findings above are processed; the retrospect queue is cleared independently of pending acceptance/release work.

## Third local checkpoint — preserve daily generation-limit behavior

| Queued finding | Disposition |
|---|---|
| Bridge reused auth cooldown text and Retry-After 60 for the backend daily fuse | Added a regression assertion which failed with the incorrect short-wait message. The bridge now emits the existing daily-limit message and omits the short retry header, while auth cooldown behavior remains unchanged. All 23 lifecycle leaf cases pass. L-032. |
| Isolated build placed dependencies under /deps through a symlink | The first build failed during package resolution before compilation. Inspection confirmed styled-jsx existed; mounting dependencies directly under /app/node_modules restored Node's real-path lookup. The fresh container production build and TypeScript check passed. L-033. |

Focused ESLint passed. Independent read-only review found no actionable issue within this fix; named review tools remain unavailable. The build ran in a copied container workspace and did not replace/restart the existing local web server, so no new browser-rendered result is claimed. The browser inventory contained no open Resend or Spaceship page; that does not establish whether the user has an authenticated session elsewhere. Cloud readiness remains unconfirmed.

Portable lessons were saved. The oldest non-recurring active entry L-003 was expired with its history retained to keep 30 active entries. These findings are processed and the queue is cleared; production/recovery/rollback requirements remain open.

## Fourth local checkpoint — browser fault and account-switch evidence

The browser verified logout and direct account switching during active delayed analysis, preservation/edit/save of the old account's draft, empty new-account draft lists, pre-stream backend 401/503 handling, auth Redis outage, and exact draft recovery after restoring service and reloading. Fixture controls returned to normal. Focused fixture lint passed; no product code changed in this checkpoint.

Independent review clarified the evidence boundary: canceling the fixture clears its timer, so the run proves cancellation/preservation rather than independent rejection of delivered stale chunks. Injected HTTP 401/503 happen before stream start. `testresults.md` records these distinctions and keeps T11/T12 partial. Existing L-006/L-017 evidence discipline was applied; no new root-cause lesson or repeated hit is invented for a limitation correctly retained as pending. The review observation is processed and the queue cleared. No cloud access, deployment or completion is claimed.

## Fifth checkpoint — live platform grounding and source restoration authorization

Read-only CLI inspection found Node 24.x on the frontend project, frontend deployment functions in iad1, and the backend in hnd1. The initial Node 22 proof and shared-Tokyo description were insufficient. Added Node 24.21.0 lifecycle/runtime/recovery verification (36 leaf cases pass), plus a passing isolated production build/TypeScript check. Corrected infrastructure context and recorded the actual existing deployment pair in operations.md. L-001 records the second environment-parity occurrence; its container rule is already promoted, while extending automated enforcement to runtime-major parity is only proposed. L-015's live-platform grounding rule was followed for region inspection, with no new duplicate hit.

The old source project is inactive and matches the local configured Supabase URL. The user explicitly authorized same-project restoration with no payment or user modification. A narrow control procedure is prepared to verify the exact identity and free plan before its sole restore call. Credential retrieval remains a live wait on macOS Keychain (tool session 32806); no restore request has been sent at this checkpoint. Do not restart the mutation merely because observation times out; inspect the existing operation/state first. This is separate from pending Neon/Resend configuration and production cutover.

The platform-grounding finding is processed, portable memory updated, and the queue cleared. No production deployment, migration completion or successful source restoration is claimed.

## Sixth checkpoint — dependency research and source access

The registry inspection helper initially mixed CommonJS `require` and top-level `await`. It failed before registry retrieval or artifact writes. Rerunning with explicit ESM mode and imports completed the metadata research. This is a mechanical tooling correction, not an application regression; no new root-cause lesson or repeated hit is claimed. L-030's queue-disposition rule is applied and the processed queue is cleared.

The reviewable conditional dependency-maintenance proposal is in `security-remediation.md`. Its candidate metadata is research evidence only: approval, final lock resolution/provenance, installation and regression verification remain pending. No security-upgrade pass is claimed.

The existing read-only credential preflight in session 32806 remains pending on macOS Keychain. A browser fallback opened the exact Supabase project URL and reached the sign-in page, so this browser does not currently provide an authenticated restoration path. No restore POST, payment, user modification or production cutover was performed. The user's same-project restoration approval remains valid; the missing access step does not require requesting that approval again.

## Seventh checkpoint — observable stale-client-response rejection

| Queued finding | Disposition |
|---|---|
| Simulated hook runner was linted as an invalid React hook call | Invoke the transpiled export explicitly in the non-React harness. Production code unchanged; focused lint and all nine client-race cases pass. Mechanical harness correction, no new general lesson. |
| Stopped output timer concealed potentially queued stale tokens | Added an overlapping old/new stream case with the new flush timer active. Guarded code produces `Fresh`; removing guards in the in-memory negative control produces `STALEFresh`. L-016 records the third observed failure-detection gap; existing promotion proposal remains pending. |

Independent review confirmed the targeted gap was resolved. No product defect was found or production module changed in this checkpoint. The harness uses actual client/SSE code but simulated hooks; testresults preserves that boundary and T12 remains partial. Portable memory is updated and the processed queue is cleared. Source restoration and external configuration still require the pending access step; no cloud mutation or release is claimed.

## Eighth checkpoint — security upgrade, R2 journal and Neon preparation

The approved security candidate passed provenance, audit, build and local auth/browser checks and was applied to local manifests. The user selected independent encrypted R2 storage; a locally tested journal implementation is now present. The latest user direction then limited this checkpoint to completing Neon configuration and leaving real mail testing to the user. The new dedicated Free Singapore database is connected and schema-initialized without imported users. Production remains unchanged; commit is conditional on successful user testing, push still unapproved.

Queue dispositions:
- Exclusive workspace copy targeted an already-created Docker mount: corrected to a fresh child directory before candidate installation; mechanical setup correction, no application defect.
- Journal review findings on incomplete publication, restore tombstones and identical-directory old-source/session resurrection: L-034; immutable intent/completion plus durable cursor and regressions added. Remaining pre-cursor/restore-interruption recovery gaps stay explicitly pending in operations.md.
- History scans/lifetime cap, pool starvation, concurrent-reader exclusion and provider timeouts: L-035; bounded reverse-key head lookup, shared/nonblocking locks, held-client capture and bounded S3 transport implemented and tested locally.
- Verification closure lost token narrowing during build: bound validated token and declared the Response return type; build rerun passed. Mechanical type-integration correction.
- Neon internal pg_stat_ssl differed from actual client TLS: recurrence recorded in L-017, with socket encryption/authorized-certificate proof before schema apply. Promotion is proposed, not approved.
- Provisioning CLI auto-added official skill files: L-036; changes retained and explicitly recorded, suggested dependencies not installed.
- Two documentation patches failed exact-paragraph matching before modifying files: re-grounded the paragraphs, applied bounded edits; no product failure or new lesson.

L-004/L-007/L-010 are expired with history retained to maintain the 30-active-entry cap. Portable lessons were updated. Named code/security gates remain unavailable; independent review and focused tests are not represented as named gate passes. Processed queue cleared; spec remains partial and release/recovery requirements remain open.

## Ninth checkpoint — authorized compatibility release

The user explicitly authorized commit, push and deployment, superseding the earlier Git hold. Fresh cloud inventory still lacks the required Better Auth runtime credentials/import/journal, so the release preserves default Supabase mode. Independent review found no blocker in that mode and reconfirmed the previously recorded Better Auth pending-intent repair gap.

The expanded lint selection re-exposed three existing workspace/profile set-state-in-effect findings. HEAD contains the same effect patterns. These remain baseline findings, not a new application regression, and no full-lint pass is claimed. Focused auth lint and audit were actually run after the original chain stopped at lint; both passed. This applies L-006's evidence boundary and L-030's explicit queue disposition; no new root-cause failure or repeated hit is asserted. Plain-assert backend regression modules were run through their actual entry points rather than counted as unittest-discovered cases. One documentation patch rejected a mismatched anchor without changing files; re-grounding and a shorter exact anchor resolved this mechanical tooling issue.

Release evidence is in release.md. The processed queue is cleared while the overall migration and activation prerequisites remain incomplete.
