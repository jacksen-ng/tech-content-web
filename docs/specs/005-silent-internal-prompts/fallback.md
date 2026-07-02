# Fallback — silent internal prompts

## Blast radius
If this change breaks, structured workflow actions may stop showing assistant output in the left conversation, or normal chat messages may stop appearing. Draft generation could still work but become harder to observe.

## Detection
- Browser shows no assistant output after clicking `ブリーフ候補を作る` or `構成案を作る`.
- Proposal card no longer appears after outline generation.
- Console or toast shows request errors.
- Docker frontend build fails.

## Rollback procedure
1. Revert the commit that implements spec `005-silent-internal-prompts`, with explicit git approval.
2. Rebuild and restart the local frontend container.
3. If already deployed, push the rollback commit with explicit approval and wait for the frontend Cloud Run deploy workflow to succeed.

## Verified
- [ ] procedure actually executed or rehearsed at least once
