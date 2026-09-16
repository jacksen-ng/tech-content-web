# Compatibility release — 2026-09-16

## Authorization and scope

The user explicitly authorized commit, push and deployment on 2026-09-16, superseding the earlier conditional commit and withheld push. This release publishes the migration implementation and the approved security maintenance in the existing Supabase preparation mode. It does not activate Better Auth or claim the complete migration acceptance criteria passed.

Fresh Vercel environment inventories show `AUTH_MODE` absent on both projects. The frontend and backend therefore select Supabase. Existing public Supabase settings and the backend issuer remain configured. Only the dedicated production Neon connection has been added; Resend delivery credentials, matching new-auth runtime credentials, the production recovery journal and real identity reconciliation are not complete. Enabling Better Auth now would prevent working login.

The frontend configuration selects Singapore (`sin1`); the backend remains Tokyo (`hnd1`). Canonical application URLs are unchanged. No real email is sent during release verification.

## User-visible effects

- Existing Supabase magic-link login remains selected.
- Chat persistence now verifies the authenticated user's ownership before reading, extending or writing a conversation. Old ownerless conversation context is not reused.
- Drafts and preferences are account-scoped. Legacy local data remains preserved and requires explicit import.
- Account changes stop stale streams and keep the current editor available for saving.
- Next.js and reviewed compatible dependencies receive the approved security updates.

## Review and validation

An independent read-only review found no blocking default-Supabase regression: login/callback and bearer verification remain selected; session-mode discovery does not initialize Better Auth; new-auth routes fail unavailable without new credentials; owner checks use the verified Supabase UUID and preserve daily fuse namespaces.

Named `/code-review` and `/security-review` tools remain unavailable. Focused review and tests are evidence, not a claim those named gates passed. Prior unrelated full-lint findings remain documented in `testresults.md`.

Fresh container checks and deployed endpoint observations are recorded below as they finish. A successful compatibility deployment does not satisfy the outstanding Better Auth real-mail, import, recovery/rollback or two-hop streaming acceptance criteria.

## Deferred activation blocker

Fresh release checks: Node 24 proofs passed all 76 reported test entries (including parents), with zero failures or skips. Backend authentication/journal passed 22 unittest cases; separate executable runners passed 4 provider, 12 guided-step and 6 tool-facts checks. Fresh isolated Node 24 / Next.js 16.3.5 build and TypeScript passed. Focused auth lint passed and npm audit reported zero vulnerabilities. A focused secret-pattern scan found no suspected real credential.

Expanded lint separately found three pre-existing `react-hooks/set-state-in-effect` errors in workspace effects and profile hydration. The same effect code is present in HEAD; no full-lint pass is claimed. Real mail remains untested.

The independent encrypted journal has no supported repair path when intent publication succeeds but advancing the database cursor fails. Admissions remain closed in that state. This previously recorded issue must be resolved and tested before Better Auth activation; it does not execute in this release's Supabase mode.

## Commit boundary

The release includes migration code, tests, approved dependency updates and spec evidence. Pre-existing edits to `AGENTS.md`, `CLAUDE.md` and harness workflow instructions, plus the Neon CLI's automatically installed skills and `skills-lock.json`, remain outside this commit. No credentials or temporary evidence under `/tmp/tcw-auth042/` are included.
