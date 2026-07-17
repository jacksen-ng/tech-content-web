# Testing — Claude Sonnet 5 as a selectable content-generation model

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Backend AnthropicProvider

- [ ] Registry resolves `"claude"` — verify via `docker run --rm -i --env-file backend/.env <backend-image> python - <<'PY'` script asserting `get_provider("claude").name == "claude"` and that `"claude"` is in the `ProviderName` literal (L-003: `-i` and confirm real stdout).
- [ ] Real generation on `claude-sonnet-5` — same docker heredoc pattern: `generate()` with a trivial prompt returns non-empty text and `finish_reason == "stop"`; log line confirms the model id used.
- [ ] Sampling params dropped — call `generate(..., temperature=0.7)` (the ABC default): succeeds; would 400 if temperature were forwarded to the API.
- [ ] `generate_json` — request a small schema (e.g. `{"title": str, "score": int}`); assert `json.loads` succeeds and keys match.
- [ ] `stream()` — iterate and assert at least 2 non-empty chunks arrive.
- [ ] Tool round-trip — one `ToolDecl`, force a call, feed a `FunctionResponsePart` back, assert a final text answer (mirrors how MainAgent drives the loop).
- [ ] Refusal guard — code path check (unit-level): a `stop_reason == "refusal"` response yields an error-text `StepResult`, not an index crash.
- [ ] OpenAI regression — `get_provider("openai").generate()` still returns text (default path untouched).

## Slice 2 — Frontend selector

- [ ] Container lint/build passes — `docker compose build frontend` (L-001: never host npm).
- [ ] Selector shows both options — `docker compose up -d --build` (L-002: recreate, then hard-refresh), manual check: IntentColumn offers GPT / Claude; WorkflowPanel toggle cycles labels `OpenAI GPT-5.4 nano ⇄ Claude Sonnet 5`.
- [ ] End-to-end via UI — select Claude, run a generation flow; DevTools network tab shows `"provider":"claude"` on the request; response streams to the editor; action-state copy renders in Japanese as before.
- [ ] Default regression — with GPT selected (default), the flow behaves exactly as before.

## Slice 3 — Infra config

- [ ] `rg -n 'ANTHROPIC_API_KEY|ANTHROPIC_MODEL|OPENAI_MODEL' .github/workflows/deploy-backend.yml` shows the two new vars and `OPENAI_MODEL=gpt-5.4-nano` (gpt-4o gone).
- [ ] `git status` lists every new/modified file — new provider module, schema, configs, frontend files, spec docs (L-005) — before the spec is called shippable.
