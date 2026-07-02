# Fallback — workflow progress UI

Written before implementation, while calm. Executed with per-action approvals on a circuit-breaker trip or post-ship failure.

## Blast radius
- Users of the main workspace left column may lose clarity during brief suggestion, outline generation, or existing-content analysis.
- Proposal accept / decline controls could become inaccessible if result rendering is broken.
- Brief suggestion chips could still work while the workflow result surface is confusing, or vice versa.
- The right Markdown editor and backend generation path should remain unaffected unless page wiring regresses.

## Detection
- Browser scenario shows brief/outline/analyze results missing or duplicated.
- Proposal confirmation card is absent after `構成案を作る` or `分析する`.
- Source pills or provider-switch labels disappear from visible workflow results.
- Docker build/lint fails.
- User reports that the app again looks like a chat transcript during brief generation.

## Rollback procedure
1. Stop implementation and report the failing criterion with evidence.
2. Revert only the frontend files touched by this spec after explicit approval for the git action or manual rollback action.
3. Recreate the frontend container with the last known working code.
4. Re-run the spec's browser scenario to confirm the previous chat-based behavior is restored.
5. If already deployed, redeploy the previous Cloud Run frontend revision after explicit approval.

## Verified
- [ ] procedure actually executed or rehearsed at least once
