# Testing — GPT-5.6 Luna migration

## Slice 1 — Align tracked model configuration

- [x] Backend settings and provider defaults both equal `gpt-5.6-luna` — verify via an assertion
  inside the backend Docker service.
- [x] `.env.example` documents exactly one `OPENAI_MODEL=gpt-5.6-luna` line — verify via a
  read-only assertion inside the backend Docker service.
- [x] The OpenAI picker option is exactly `OpenAI GPT-5.6 Luna`, and no active frontend/backend
  default still references `gpt-5.4-nano` — verify via scoped repository search plus the frontend
  production build in Docker.

## Slice 2 — Align production secrets and selection

- [x] The local key can retrieve the `gpt-5.6-luna` model — verify via the OpenAI Models API while
  emitting only the returned model id and sanitized error fields.
- [x] Vercel lists encrypted Production variables named `OPENAI_API_KEY` and `OPENAI_MODEL` — verify
  via `vercel env ls production` from the linked backend project; do not inspect or print values.
- [x] The production variables work behaviorally after deployment — verify with the authenticated
  production chat smoke turn, not by pulling or grepping masked environment values.

## Slice 3 — Verify and roll out

- [x] The existing provider completes live text, streaming, function-tool, and structured-output
  probes against `gpt-5.6-luna` — verify inside the backend Docker service with bounded prompts and
  sanitized output.
- [x] Existing dependency-free backend checks pass — verify via
  `docker compose run --rm -T backend python -m tests.test_openai_provider`,
  `docker compose run --rm -T backend python -m tests.test_tool_facts` and
  `docker compose run --rm -T backend python -m tests.test_guided_steps`; `pytest` is deliberately
  absent from the production image.
- [x] The frontend production build passes — verify via `docker compose build frontend`.
- [x] Git-integrated backend and frontend Vercel deployments reach Ready — verify via Vercel
  deployment inspection and build-log review.
- [x] Production displays `OpenAI GPT-5.6 Luna` and one authenticated OpenAI chat turn completes —
  verify in the browser against the deployed frontend.
- [x] No full API key appears in tracked content or captured test output — verify via scoped secret
  review without printing the key.
