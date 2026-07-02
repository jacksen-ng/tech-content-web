# Fallback — brief-assist UI

Written before implementation. Executed only with required per-action approvals.

## Blast radius
- Generate-new intake could block users from getting to outline generation if suggestion state or brief
  merge logic fails.
- Backend suggestion prompts could return malformed JSON or overly broad suggestions.
- Existing improve-existing flow should be low risk, but shared `ArticleBrief` and proposal rendering
  could regress if the contract changes carelessly.

## Detection
- Frontend build or TypeScript fails.
- Backend schema smoke fails for old chat requests or new brief suggestion requests.
- In-app browser cannot select topic/audience/tool candidates.
- `構成案を作る` remains disabled after a valid topic/brief.
- Generated suggestion text includes forbidden engagement/prediction numbers.
- User reports the form overwrites their manual text without consent.

## Rollback procedure
1. Revert the implementation edits for spec `004-brief-assist-ui` after explicit git approval.
2. Rebuild the frontend and backend images in Docker.
3. Recreate the running frontend/backend containers so the previous UI is actually served.
4. Re-run the spec 003 smoke path: choose `新しく記事を作る`, enter a topic, generate outline, confirm
   Markdown generation.
5. If deployed, redeploy the last known-good Cloud Run revisions after explicit approval.

## Verified
- [ ] procedure actually executed or rehearsed at least once

