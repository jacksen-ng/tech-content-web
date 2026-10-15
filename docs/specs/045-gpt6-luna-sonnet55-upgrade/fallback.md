# Fallback — GPT-6 Luna and Claude Sonnet 5.5 upgrade

Written before implementation. Execution remains subject to the repository's Git and delete
approval rules.

## Blast radius

An incompatible model or parameter set breaks OpenAI or Claude chat, article generation, guided
analysis/outline calls, and KnowledgeAgent availability judgments for every signed-in workspace user.
A stale label alone misrepresents the active model.

## Detection

- Live probes return model-access, unsupported-parameter, tool, structured-output, or streaming
  errors.
- Backend deployment fails, or `/health` stops responding normally.
- Authenticated `/chat/stream` emits a provider error event, or Claude turns go silent.
- Production labels do not match the configured models.

## Rollback procedure

1. OpenAI only: run `vercel env update OPENAI_MODEL production` with `gpt-5.6-luna` (the last verified
   value; the widened gate keeps GPT-5.6 parameters intact), then redeploy the backend.
2. Claude or code-level failure: promote the previous Ready backend/frontend deployments in Vercel
   (instant rollback), or `git revert` the upgrade commit and push — Git actions only with explicit
   approval.
3. Verify `/health`, the previous labels, and one authenticated turn per provider.

## Verified

- [ ] Procedure actually executed or rehearsed at least once
