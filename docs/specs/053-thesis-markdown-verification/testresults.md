# Test results — 053

Run 2026-12-16 (JST) in the cloud session container (Python 3.13.18 venv from
`backend/requirements.txt`, Node 22.23.5 / npm 10.9.9, `npm ci`). Docker was not available in the
container, so the CLAUDE.md container rule could not be followed; the host here is a linux cloud
container, not the author's Mac.

| ID | Result | Evidence |
|---|---|---|
| T1-T9 | PASS | `python -m tests.test_verification_section`: ALL 12 VERIFICATION-SECTION CHECKS PASSED |
| T10 | PASS with pre-existing failure | concise 7/7, guided 12/12, openai 7/7, practice 7/7, tool facts 6/6, auth journal OK. `test_auth_migration` 1 error (`test_rotation_refreshes_after_cooldown_without_extending_stale_keys`, PyJWT 2.15.1); the same error occurs on unmodified HEAD ad82e1b, unrelated to this change |
| T11 eslint | no new findings | 10 problems (8 errors, 2 warnings) on both HEAD and this branch, identical list (react-hooks/set-state-in-effect etc.) |
| T11 tsc | PASS | `npx tsc --noEmit` exit 0 |
| T11 build | PASS | `next build` exit 0, 15 routes |
| T11 render | PASS | server render: without remark-gfm the table is one `<p>` of pipes; with it a `<table>` with `style="text-align:right"` on numeric columns; code block, list, link unchanged; `<b>raw</b>` still escaped |
| audit | no new advisories | `npm audit`: 17 (3 critical, 3 high, 10 moderate, 1 low), all in pre-existing packages (next, better-auth, cross-spawn, sharp, zod, eslint tooling...); none in remark-gfm or its new transitive packages |
| sample | PASS | `python3 sample.py` printed `300`, exit 0 (2026-12-16T03:16:02Z, Python 3.13.18) |
| T12 | pending | live runs need the deployed site and a signed-in session; see the thread report |
