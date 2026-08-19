# Fallback — Workspace selector copy cleanup

## Blast radius
If the change is wrong, workspace users may see unintended spacing or missing workflow labels on the
initial selector. Workflow processing, generated content, backend behavior, and stored data are not
affected.

## Detection
- One of the requested helper strings still appears.
- The main question or either workflow action name disappears.
- A workflow card no longer enters its corresponding flow.
- The frontend Docker build fails.

## Rollback procedure
1. Stop further rollout or verification and identify the spec 039 component edit.
2. Restore the prior `WorkflowSelector` markup only; any discard, git restore, or revert requires its
   own explicit approval before execution.
3. Rebuild and recreate the frontend container with Docker.
4. Re-run all checks in `testing.md` against the restored selector.
5. If already deployed, roll back to the last known-good Vercel frontend deployment only after the
   user explicitly approves that external action.

## Verified
- [ ] Procedure actually executed or rehearsed at least once.
