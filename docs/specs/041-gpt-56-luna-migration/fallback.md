# Fallback — GPT-5.6 Luna migration

Written before implementation. Execution remains subject to the repository's Git and destructive
action approvals.

## Blast radius

An invalid or incompatible model/key configuration can break OpenAI chat, article generation,
KnowledgeAgent availability judgments, and fallback-to-OpenAI turns for every signed-in workspace
user. A stale frontend label alone misrepresents the active production model.

## Detection

- Live provider probes return authentication, model-access, unsupported-parameter, function-tool,
  structured-output, or streaming errors.
- The backend deployment fails or `/health` stops responding normally.
- Authenticated `/chat/stream` returns a provider error or fails to emit normal stream events.
- The production picker label does not match the configured production model.

## Rollback procedure

1. Set Vercel Production `OPENAI_MODEL` back to the last verified working value
   `gpt-5.4-nano`, preserving the rotated API key unless the key itself is the failure.
2. Redeploy the previous Ready backend deployment through Vercel, or revert the migration commit
   and push only with explicit Git approval.
3. If the rotated key is proven invalid, restore the previous production key only if it remains
   available and the user explicitly authorizes that secret write; otherwise keep production
   unavailable rather than guessing a credential.
4. Verify `/health`, the previous model label, and one authenticated chat turn.

## Verified

- [ ] Procedure actually executed or rehearsed at least once

## Circuit-breaker review

- The pre-deploy blocker was resolved with the user-approved Chat Completions compatibility path:
  GPT-5.6 function-tool requests send `reasoning_effort=none`.
- Live local probes passed text, streaming, function tools, tool-result replay, and structured JSON.
- The new backend and frontend production deployments reached Ready and passed health, label, and
  authenticated generation checks. The preceding Ready deployment remains the immediate rollback
  target if a later production-only issue appears.
