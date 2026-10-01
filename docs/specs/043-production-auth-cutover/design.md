# Design — Production auth cutover

- **Status:** implemented (closed 2026-10-01)
- **Spec:** 043-production-auth-cutover

No UI code changes in this spec. The two login flows were designed in
[spec 042 design.md](../042-better-auth-migration/design.md) and are already deployed behind
`AUTH_MODE`. This document records only the user-visible delta the flip produces, so the smoke
test in `testing.md` knows what correct looks like.

## What the user sees before and after

| Step | Supabase mode (now) | Better Auth mode (after) |
|---|---|---|
| `/login` | Japanese email form, Supabase browser SDK sends the link | Same form, the Next.js server sends the link through Resend |
| Sender | Supabase default sender | `login@auth.jacksen-ng.com` |
| Opening the link | Implicit flow, the callback signs in automatically from the URL fragment | Explicit confirmation, the user presses a button and the browser POSTs to verify |
| Session storage | Browser-held Supabase session | Same-origin HttpOnly cookie, fixed seven days, no silent refresh |
| Generation request | Browser bearer token straight to FastAPI | Same-origin POST to the Next.js bridge, which mints a 60-second token server-side |
| Account switch warning | Not shown | Shown on the confirmation screen regardless of hydration timing |

## Copy

All user-facing strings already exist in the shipped components and stay Japanese. No new copy is
written by this spec. The error strings the bridge returns are the Japanese map in
[auth-http.ts](../../../frontend/lib/server/auth-http.ts).

## One-time effect

Every existing session is invalidated by the flip. The user signs in once more after cutover. This
is expected, is stated in `requirement.md`, and is not an error condition.
