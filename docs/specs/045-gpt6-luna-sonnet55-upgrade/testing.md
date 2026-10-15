# Testing — GPT-6 Luna and Claude Sonnet 5.5 upgrade

## Slice 1 — Provider compatibility and defaults

- [x] Settings and provider defaults equal `gpt-6-luna` / `claude-sonnet-5-5` — assertion inside the
  backend Docker service.
- [x] GPT-6 and GPT-5.6 tool / text / stream / JSON parameter checks pass and the older-model check
  still keeps `temperature` — `docker compose run --rm -T backend python -m tests.test_openai_provider`.
- [x] Existing checks still pass — `python -m tests.test_tool_facts` and
  `python -m tests.test_guided_steps` in the backend container.

## Slice 2 — Labels and config docs

- [x] Picker labels are exactly `OpenAI GPT-6 Luna` and `Claude Sonnet 5.5`; no active
  frontend/backend default or env example still names `gpt-5.6-luna` or `claude-sonnet-5` — scoped
  `git grep` (excluding specs, lessons, tests that intentionally cover GPT-5.6).
- [x] Frontend production build passes — `docker compose build frontend`.

## Slice 3 — Verify and roll out

- [x] Live probes through the real adapters for `gpt-6-luna` and `claude-sonnet-5-5`: text, stream,
  function-tool call plus tool-result replay, structured JSON — backend container, sanitized output
  (status, finish reason, short text only; never keys).
- [x] Vercel Production `OPENAI_MODEL` updated — user runs the script; agent confirms the name is
  still listed via `vercel env ls production` and confirms the value behaviorally (smoke turn).
- [x] Backend and frontend deployments for the pushed commit reach Ready — `vercel ls` / inspect,
  build-log review for warnings.
- [x] Production picker shows both new labels, and one authenticated generation turn per provider
  completes without a provider error — browser check against the deployed frontend.
- [x] No API key appears in tracked content or captured output — scoped secret review.
