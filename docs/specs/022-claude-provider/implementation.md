# Implementation — Claude Sonnet 5 as a selectable content-generation model

- **Proposed branch:** `feature/022-claude-provider` (creating it is a git action, approved per-action at Phase 8)

## Slices

1. **Backend AnthropicProvider** (surface: tcw-backend)
   - `backend/agents/providers/anthropic_provider.py` — implements the `LLMProvider`
     ABC mirroring `openai_provider.py`'s shape: lazy SDK import with a clear
     rebuild-the-image error, neutral `Message` ↔ Anthropic Messages translation,
     tool-call id pairing via `tool_use_id`.
     Claude-specific constraints (from the claude-api reference, 2026-07):
     - model `claude-sonnet-5` exactly (no date suffix), from `settings.ANTHROPIC_MODEL`;
     - DO NOT forward `temperature`/`max_tokens=None` naively: Sonnet 5 rejects
       non-default sampling params with 400 → drop `temperature` entirely (docstring
       records why); `max_tokens` is REQUIRED → default 16000 when the caller passes None;
     - omit `thinking` (adaptive by default on Sonnet 5);
     - `generate_json` → structured outputs via `output_config={"format":
       {"type": "json_schema", "schema": ...}}` (plain JSON-mode instruction fallback
       if schema is None, matching the OpenAI provider's contract);
     - `stream()` = text-only final pass (tools never passed), same as other providers;
     - `is_quota_error` → `anthropic.RateLimitError` / HTTP 429;
     - check `stop_reason == "refusal"` before reading content; surface as error text.
   - `backend/agents/providers/schema.py` — add `to_anthropic(ToolDecl)` returning
     `{name, description, input_schema}` (JSON Schema), mirroring `to_openai`.
   - `backend/agents/providers/__init__.py` — `ProviderName` gains `"claude"`;
     `_get_or_build` constructs `AnthropicProvider(api_key=settings.ANTHROPIC_API_KEY,
     model=settings.ANTHROPIC_MODEL)`; exports updated.
   - `backend/core/config.py` — `ANTHROPIC_API_KEY: str = ""`,
     `ANTHROPIC_MODEL: str = "claude-sonnet-5"`.
   - `backend/api/schemas/chat.py` — `LlmProvider` literal gains `"claude"`.
   - `backend/requirements.txt` — `anthropic>=0.117` (install happens only inside the
     Docker image build; adding + building is a per-action approval).
   - Local `.env` — `ANTHROPIC_API_KEY` already in place (user confirmed 2026-07-17;
     never committed).

2. **Frontend selector** (surface: tcw-frontend)
   - `frontend/lib/types.ts` — `LlmProvider` union gains `'claude'`
     (`provider_switch`/`n_switch` literals unchanged — auto-fallback never emits claude).
   - `frontend/components/intent/IntentColumn.tsx` — `PROVIDER_OPTIONS` gains
     `{ value: 'claude', label: 'Claude' }`.
   - `frontend/components/workflow/WorkflowPanel.tsx` — `MODEL_LABELS` gains
     `claude: 'Claude Sonnet 5'`; bottom model button becomes an `openai ⇄ claude`
     toggle with per-provider icon (see design.md). No new dependency.

3. **Infra config** (surface: tcw-cloud-infra) — file edits only; deploy NOT executed
   - `.github/workflows/deploy-backend.yml` — append
     `ANTHROPIC_API_KEY=${{ secrets.ANTHROPIC_API_KEY }},ANTHROPIC_MODEL=claude-sonnet-5`
     to the `--set-env-vars` list AND fix the drift `OPENAI_MODEL=gpt-4o` →
     `OPENAI_MODEL=gpt-5.4-nano`.
   - Manual user step (documented, not automated): create the `ANTHROPIC_API_KEY`
     GitHub Actions secret before the next deploy.

## Authorized Tier-2 actions

Implementation edits listed above; local verification runs via `docker compose` /
`docker run --rm -i` (L-003); container lint/build for the frontend (L-001/L-002);
testresults.md + doc updates. NOT authorized: any git action, any delete, and the
`requirements.txt`-triggered image rebuild/install — each waits for its own approval.

## Deviation log

- 2026-07-17 (Phase 7, from the partial code-review before the user waived the gate):
  `.github/workflows/deploy.yml` (manual-fallback deploy) carries a second env line for
  the same Cloud Run service — updated to match deploy-backend.yml (ANTHROPIC vars +
  gpt-5.4-nano) so a manual fallback deploy cannot wipe the new configuration.
- 2026-07-17 (Phase 6 ground-drift): `IntentColumn` is not imported by any route —
  legacy of the pre-workflow workspace; the tcw-frontend skill snapshot was stale.
  The reachable selector surface is the WorkflowPanel pill only. The
  `PROVIDER_OPTIONS` edit is retained (harmless, keeps the component consistent if
  revived); approved intent (Claude selectable in the UI) is delivered by the pill.
