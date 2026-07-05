# Requirement — OpenAI GPT-5.4 nano model

- **Status:** implemented
- **Spec:** 008-openai-gpt-54-nano-model

## Problem / why now
The OpenAI provider still defaults to GPT-4o, and the workflow UI still labels the OpenAI choice as GPT-4o. The requested change is to move the app's OpenAI model target to GPT-5.4 nano so the demo uses a newer, lower-cost model while preserving the existing provider architecture.

## In scope
- Interpret the user's `5.4nano` request as the official OpenAI API model id `gpt-5.4-nano`.
- Update the backend OpenAI default model values used when `OPENAI_MODEL` is not explicitly set.
- Update the local `.env` model override so the current Docker/local runtime uses `gpt-5.4-nano`.
- Update `.env.example` so new local environments point at `gpt-5.4-nano`.
- Update the existing frontend model label from `OpenAI GPT-4o` to `OpenAI GPT-5.4 nano`.
- Keep the current Chat Completions, streaming, function calling, and structured-output implementation path.

## Out of scope
- Do not migrate from Chat Completions to Responses API.
- Do not tune prompts, reasoning effort, verbosity, or generation parameters.
- Do not change provider selection behavior or add visible model-selection options.
- Do not add or update dependencies.
- Do not change historical specs or prior test-result records that mention GPT-4o.
- Do not change deployment secrets or Cloud Run Secret Manager values in this task.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** The workflow panel model pill remains in the same location and style. Only the Japanese-adjacent model display string changes from `OpenAI GPT-4o` to `OpenAI GPT-5.4 nano`; no new loading, empty, or error states are introduced.
- **Backend/API:** No endpoint or wire-contract change. The OpenAI provider default and settings default move to `gpt-5.4-nano`; explicit `OPENAI_MODEL` environment overrides continue to win. The 5-agent loop, tool gating, grounding gate, SSE events, and quality-number surfaces are unchanged.
- **Data/DB:** n/a. No persistence, crawler, GCS raw layout, or locked data-source changes.
- **Cross-cutting:** No new dependency. Scope stays within AI-coding article generation. Security surface is limited to avoiding secret exposure while editing environment files. Local runtime is updated through `.env`; rollout still requires updating runtime `OPENAI_MODEL` wherever production currently overrides it because code defaults alone do not mutate deployed secrets. Blast radius is failed or degraded OpenAI chat turns if the model is unavailable for the configured API account.

## Acceptance criteria
1. Backend code defaults reference `gpt-5.4-nano` instead of `gpt-4o`.
2. `.env.example` documents `OPENAI_MODEL=gpt-5.4-nano`.
3. Local `.env` sets `OPENAI_MODEL=gpt-5.4-nano` without exposing or changing API key contents.
4. The workflow model pill displays `OpenAI GPT-5.4 nano`.
5. The backend image builds successfully in Docker.
6. The frontend image builds successfully in Docker.
7. A source scan finds no remaining active runtime/default/UI references to `gpt-4o`, except historical docs, test results, or intentionally unrelated text.

## Delegated decisions
- Interpret `5.4nano` as `gpt-5.4-nano`, based on the official OpenAI model page.
- Keep this as a literal model-string replacement, not a broader GPT-5.4 prompt or API migration.

## Open questions
None.
