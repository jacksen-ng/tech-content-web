# Fallback — Transparent app navbar

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius

Cosmetic only: worst case the navbar looks wrong (illegible tabs, missing separation)
on /workspace, /library, /style-guide. No behavior, data, or backend involvement.

## Detection

Visual — the Phase 6 manual check, or the user spotting it in the running app.

## Rollback procedure

1. Restore the three removed/changed declarations in `.app-navbar`
   (`background: rgba(242, 242, 239, 0.7)`, `backdrop-filter: blur(20px)
   saturate(1.15)`, `border-bottom: 1px solid var(--color-app-line)`) — a plain edit,
   or `git revert` of the slice commit (git action → its own approval).
2. `docker compose up -d --build frontend`, hard-refresh.
3. No data reversal (none exists).

## Verified

- [ ] procedure actually executed or rehearsed at least once
