# Requirement — GPT-6 Luna and Claude Sonnet 5.5 upgrade

- **Status:** implemented
- **Spec:** 045-gpt6-luna-sonnet55-upgrade

## Problem / why now

OpenAI released the GPT-6 family (`gpt-6-astra`, `gpt-6-sol`, `gpt-6-luna`) and Anthropic released
Claude Sonnet 5.5 (`claude-sonnet-5-5`, 2026-09-28). The workspace still runs `gpt-5.6-luna` and
`claude-sonnet-5`. The user asked to move both providers to the new generation. The OpenAI provider
gates its GPT-5.6 compatibility parameters on the `gpt-5.6` prefix, so a bare model-id swap would
send GPT-6 requests the legacy parameter set that GPT-5.6 already rejected (L-022). Production
selects the OpenAI model explicitly through the Vercel `OPENAI_MODEL` variable, so a code change
alone would not change the live OpenAI model.

## In scope

- OpenAI default model becomes exactly `gpt-6-luna` (backend settings, provider default,
  `.env.example`, the local untracked `.env`, Vercel Production `OPENAI_MODEL`).
- Extend the OpenAI provider's GPT-5.6 compatibility gate (omit custom `temperature`; send
  `reasoning_effort=none` only on requests that expose function tools) to the `gpt-6` family, while
  keeping GPT-5.6 and older behavior unchanged for rollback.
- Anthropic default model becomes exactly `claude-sonnet-5-5` (backend settings, provider default
  and its docstring).
- Model picker labels become `OpenAI GPT-6 Luna` and `Claude Sonnet 5.5`.
- Update the context docs that name the current models (CLAUDE.md, AGENTS.md, tcw-backend skill).
- Live-probe both new models through the real provider adapters, then roll out through the existing
  Vercel Git integration.

## Out of scope

- `gpt-6-sol` / `gpt-6-astra`, other Claude models, Responses API migration.
- Tuning effort, thinking mode, prompts, or token limits for the new models.
- Anthropic thinking-block preservation or `thinking.display` changes (the adapter does not stream
  text between tool calls to users).
- Gemini narrator/crawler, rate-limit policy, auth, storage, dependency changes.
- Any quality construct, quality-number surface, or open thesis decision.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** `ModelSelector` label strings only; provider values (`openai`, `claude`), layout,
  states and SSE handling unchanged.
- **Backend/API:** no endpoint, request, response, or SSE contract change. `Settings.OPENAI_MODEL`,
  `Settings.ANTHROPIC_MODEL` and both `DEFAULT_MODEL` constants change. OpenAI capability gate widens
  from `gpt-5.6*` to `gpt-5.6*` + `gpt-6*`. Anthropic adapter needs no parameter change: it never
  sends `temperature`, `thinking`, or `tool_choice`, so none of the five Sonnet 5.5 breaking changes
  (official "What's new in Claude Sonnet 5.5") apply; a live tool round trip confirms this.
- **Data/DB:** n/a.
- **Cross-cutting:** no new dependency. Inside the AI-coding vertical. Secrets are not rotated and
  never printed. Production `OPENAI_MODEL` changes via `vercel env update` (no delete), run by the
  user as a reviewed script (L-038). `ANTHROPIC_MODEL` is not set in Production, so the code default
  carries the Claude change. Blast radius: every signed-in workspace chat/generation turn on either
  provider, plus KnowledgeAgent (OpenAI).

## Acceptance criteria

1. Backend defaults, `.env.example` and local `.env` select exactly `gpt-6-luna`; backend defaults
   select exactly `claude-sonnet-5-5`.
2. GPT-6 requests omit `temperature`, use `max_completion_tokens`, and send `reasoning_effort=none`
   only when function tools are present; GPT-5.6 and older-model behavior is unchanged.
3. The picker shows exactly `OpenAI GPT-6 Luna` and `Claude Sonnet 5.5`.
4. Both new models pass live text, streaming, function-tool round trip, and structured-output probes
   through the real adapters, with sanitized output.
5. Containerized backend checks and the containerized frontend build pass.
6. Vercel Production `OPENAI_MODEL` equals `gpt-6-luna` (verified behaviorally); backend and frontend
   deployments reach Ready; production shows both new labels and one authenticated turn per
   provider completes.

## Delegated decisions

- GPT-6 variant: `gpt-6-luna` (user choice; direct successor of `gpt-5.6-luna`, $0.1 / $0.5 per MTok).
- Rollout: full production rollout in this task (user choice). Commit and push still require the
  user's explicit Git approval.
- Keep Chat Completions; official GPT-6 Luna docs list it as supported and state that function
  calling on Chat Completions requires `reasoning_effort=none`, matching the existing gate.

## Open questions

None.
