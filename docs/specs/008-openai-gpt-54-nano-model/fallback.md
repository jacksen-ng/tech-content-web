# Fallback — OpenAI GPT-5.4 nano model

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a circuit-breaker trip or a post-ship failure.

## Blast radius
If `gpt-5.4-nano` is unavailable for the configured OpenAI project, OpenAI-backed chat, article generation, knowledge availability judgments, and auto-fallback-to-OpenAI turns may fail or degrade. Existing Gemini narrator behavior is unaffected.

## Detection
- Backend build or import checks fail after the model-string change.
- Frontend build fails after the model-label change.
- Runtime chat calls return OpenAI model-not-found, permission, or unsupported-parameter errors.
- The UI still shows `OpenAI GPT-4o` after the frontend container is recreated.

## Rollback procedure
1. Revert the model-string edits in `backend/core/config.py`, `backend/agents/providers/openai_provider.py`, `.env`, `.env.example`, and `frontend/components/workflow/WorkflowPanel.tsx` back to GPT-4o values.
2. Rebuild and recreate the affected containers with `docker compose up -d --build backend frontend`.
3. If production environment variables were changed outside this repo, set the deployed `OPENAI_MODEL` back to the previous working value through the existing deployment/Secret Manager path.
4. Re-run the testing checklist from this spec.

## Verified
- [ ] procedure actually executed or rehearsed at least once
