# Implementation — GPT-5.6 Luna migration

- **Proposed branch:** current `main` branch; no branch switch. Commit and push require explicit
  current-task approval before execution.

## Slices

1. Align tracked model configuration — update backend defaults, `.env.example`, and the frontend
   label — `tcw-backend`, `tcw-frontend`.
2. Align production secrets and selection — replace Vercel Production `OPENAI_API_KEY` from local
   `.env` and add `OPENAI_MODEL=gpt-5.6-luna` without exposing either value — `tcw-cloud-infra`.
3. Verify and roll out — execute live provider compatibility probes, container checks, commit/push
   through the approved Git path, inspect Vercel deployments, and smoke-test production —
   `tcw-backend`, `tcw-cloud-infra`.

## Authorized Tier-2 actions

- Edit the in-scope tracked configuration, provider-default, frontend-label, and spec files.
- Run read-only model-access checks and low-token paid compatibility probes against the user's
  configured OpenAI project.
- Run backend checks and frontend build inside Docker containers.
- Update the two named Vercel Production environment variables and inspect deployment state/logs.
- Run non-destructive production HTTP and authenticated browser smoke checks.
- No delete, dependency-install, branch, commit, push, merge, rebase, or reset action is authorized
  by this document alone.

## Deviation log

- Live compatibility probing found that GPT-5.6 Luna rejects the deprecated Chat Completions
  `max_tokens` request field. The OpenAI provider now translates its neutral `max_tokens` argument
  to the current `max_completion_tokens` field for both generated and streamed calls. This keeps
  the provider-neutral interface and approved Chat Completions scope unchanged.
- Luna also rejects custom Chat Completions `temperature` values and accepts only its default.
  The provider now omits `temperature` for the GPT-5.6 family while preserving the existing
  caller-supplied temperature behavior for earlier OpenAI model families.
- After the circuit-breaker report, the user selected the API-proposed minimal path: GPT-5.6
  requests that include function tools send `reasoning_effort=none`. Tool-free calls keep the
  GPT-5.6 default reasoning behavior.
