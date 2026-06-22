# Fallback — <feature>

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius
<what breaks for whom if this goes wrong>

## Detection
<the signals that tell us it broke>

## Rollback procedure
1. <numbered, concrete — revert range / flag off / redeploy previous Cloud Run revision / data reversal.
   Every git action or delete in here still needs its own approval when executed.>

## Verified
- [ ] procedure actually executed or rehearsed at least once
