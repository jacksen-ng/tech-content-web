# Fallback — Add study 2 results to the /slide deck

## Blast radius
One public static page (`/slide`). No API, auth, data or other route depends on it. A broken deck
during a presentation is the realistic failure.

## Detection
- T5/T6 fail (overflow, missing slide, 500, wrong title).
- The Vercel deployment for `tech-content-frontend` shows Error, or `/slide` renders blank.

## Rollback procedure
1. Before the presentation: promote the previous `tech-content-frontend` production deployment
   in Vercel (Instant Rollback) — no code change needed.
2. Then revert the spec 050 commit on `main` and push (each Git action needs the user's approval).
3. AGENTS.md / CLAUDE.md notes are reverted by the same commit revert.

## Verified
- [ ] procedure actually executed or rehearsed at least once
