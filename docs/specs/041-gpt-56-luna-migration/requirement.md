# Requirement — GPT-5.6 Luna migration

- **Status:** implemented
- **Spec:** 041-gpt-56-luna-migration

Phase 9 note (2026-09-01): the initial compatibility cycle stopped before commit. The user then
approved `reasoning_effort=none` for GPT-5.6 function-tool calls and authorized commit, push, and
deployment after the full verification set passes.

## Problem / why now

The local environment now selects `gpt-5.6-luna` and contains the user's rotated OpenAI API key,
but the tracked backend defaults, environment example, frontend model label, and Vercel Production
configuration do not yet agree. Production would continue to fall back to `gpt-5.4-nano` until a
new code default or explicit `OPENAI_MODEL` variable is deployed. The migration must align those
surfaces without exposing the new key and must verify the existing provider contract before the
Git-integrated production rollout.

## In scope

- Change the backend OpenAI default model to the exact official model id `gpt-5.6-luna`.
- Change `.env.example` to document `OPENAI_MODEL=gpt-5.6-luna`.
- Change the model-picker label to `OpenAI GPT-5.6 Luna`.
- Replace Vercel Production `OPENAI_API_KEY` from the local `.env` value without printing it.
- Add Vercel Production `OPENAI_MODEL=gpt-5.6-luna` so production selection is explicit.
- Verify model access and the existing Chat Completions provider behaviors used by the app.
- Deploy the backend and frontend through the existing Vercel Git integration and run production
  smoke checks.

## Out of scope

- Migrating the provider implementation from Chat Completions to the Responses API.
- Tuning reasoning effort, prompt wording, verbosity, caching, or the agent loop for GPT-5.6.
- Changing Claude, Gemini, fallback routing, rate-limit policy, auth, or storage.
- Adding or upgrading dependencies.
- Changing any thesis quality construct, quality-number surface, or open thesis decision.

## Impact map (decomposition — from Phase 1.5)

- **Frontend/UX:** Reuse `ModelSelector`; change only the OpenAI option label. Layout, states,
  interactions, provider values, and SSE behavior remain unchanged. The exact displayed copy is
  `OpenAI GPT-5.6 Luna`.
- **Backend/API:** No endpoint, request, response, or SSE contract changes. `Settings.OPENAI_MODEL`
  and `OpenAIProvider.DEFAULT_MODEL` move to `gpt-5.6-luna`. The five-agent loop, tool gating,
  grounding gate, existing Chat Completions translation, and quality-number surfaces are unchanged.
- **Data/DB:** n/a. No relational state, R2 layout, crawler source, or cadence changes.
- **Cross-cutting:** No dependency change and the scope remains inside the AI-coding writing
  vertical. The API key is a secret boundary: read it from `.env`, pass it directly to Vercel and
  probes, and never print it. Vercel Git integration remains the rollout path. A bad model/key pair
  can break all OpenAI chat, generation, availability-judgment, and fallback-to-OpenAI turns.

## Acceptance criteria

1. Backend defaults and `.env.example` use exactly `gpt-5.6-luna`.
2. The frontend model picker displays exactly `OpenAI GPT-5.6 Luna` for the OpenAI provider.
3. Vercel Production contains `OPENAI_MODEL` and the rotated `OPENAI_API_KEY`; no secret value is
   written to a tracked file or emitted in verification output.
4. The rotated key can access `gpt-5.6-luna`, and the live model passes the provider's text,
   streaming, function-tool, and structured-output compatibility probes.
5. Containerized backend checks and the containerized frontend production build pass.
6. The Git-integrated backend and frontend deployments reach Ready, the production model label is
   visible, and one authenticated OpenAI chat smoke turn completes without a provider error.

## Delegated decisions

- Use `gpt-5.6-luna`, explicitly selected by the user after reviewing current official pricing.
- Keep Chat Completions for this scoped rollout because the official Luna model page lists it as
  supported; treat the official recommendation to adopt Responses API as a separate migration.
- Set an explicit production `OPENAI_MODEL` in addition to changing code defaults so production
  configuration is inspectable and cannot silently depend on fallback behavior.
- For GPT-5.6 Chat Completions requests that expose function tools, set `reasoning_effort=none` as
  the user-approved minimal compatibility path. Tool-free text, stream, and JSON calls retain the
  model's default reasoning behavior.

## Open questions

None. The user granted scoped approval for commit, push, and deployment in this task.
