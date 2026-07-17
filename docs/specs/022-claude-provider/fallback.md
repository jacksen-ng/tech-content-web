# Fallback — Claude Sonnet 5 as a selectable content-generation model

Written BEFORE implementation, while calm. Executed (with per-action approvals) on a
circuit-breaker trip or a post-ship failure.

## Blast radius

- Narrow case: only users who SELECT Claude are affected — generation errors or empty
  streams on the claude path; the openai default path is architecturally untouched.
- Wide case: a broken import in `providers/__init__.py` or `config.py` takes down the
  whole backend at startup (registry is imported by deps/routes) — every provider dies,
  chat is fully down.
- Deploy-config slice: a wrong env-var edit in `deploy-backend.yml` only bites at the
  NEXT deploy (not executed in this spec); worst case the deployed backend boots
  without a working key and claude requests fail while openai keeps working.
- No data at risk: no persistence changes, in-memory sessions only.

## Detection

- Local: `docker compose logs backend` shows anthropic SDK exceptions / 4xx from
  `api.anthropic.com`; SSE error events in the UI when Claude is selected.
- Startup breakage: backend container exits or `/chat/stream` 500s for ALL providers.
- Post-deploy (later): Cloud Run logs for the backend service; claude-path errors
  with openai-path success indicates key/env wiring, not code.

## Rollback procedure

1. UI-only mute (fastest, no backend touch): remove `{ value: 'claude', ... }` from
   `IntentColumn` `PROVIDER_OPTIONS` and revert the WorkflowPanel toggle to the
   openai-only button — Claude becomes unreachable from the UI while backend code
   stays dormant. Rebuild/recreate the frontend container.
2. Full code rollback: `git revert` the slice commit(s) for this spec (each revert is
   a git action — its own approval), then `docker compose up -d --build`.
3. If already deployed (out of this spec's scope but recorded): redeploy the previous
   Cloud Run revision of `tech-content-backend` via the console/gcloud, or re-run the
   deploy workflow from the pre-spec commit.
4. Data reversal: none needed (no persistent writes on this path).

## Verified

- [ ] procedure actually executed or rehearsed at least once
