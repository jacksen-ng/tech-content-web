# Test Results — 022 Claude Sonnet 5 provider

Run: 2026-07-17, local Docker (image rebuilt with anthropic 0.117.0), live API with real key.

## Slice 1 — Backend AnthropicProvider

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Registry resolves "claude" | docker run heredoc, `get_provider("claude")` | PASS | `name=claude`, `_model=claude-sonnet-5`; ProviderName literal includes "claude" |
| Real generation on claude-sonnet-5 | live `generate()` + raw SDK model echo | PASS | API `response.model == "claude-sonnet-5"`; JA answer returned, finish_reason=stop |
| Sampling params dropped | `generate(temperature=0.7)` (ABC default) | PASS | no 400; would reject if forwarded |
| generate_json | schema {title:str, score:int} | PASS | `{'title': 'AI コーディング入門', 'score': 5}` parsed, keys exact |
| stream() | iterate text_stream | PASS | 8 non-empty chunks, 225 chars |
| Tool round-trip | ToolDecl → tool_use → FunctionResponsePart → follow-up | PASS | `finish_reason=tool_calls`, args `{'publisher': 'anthropic'}`, final text returned |
| Refusal guard | stubbed `stop_reason="refusal"` response | PASS | finish_reason=error + fixed JA notice, no index crash |
| OpenAI regression | `get_provider("openai").generate()` | PASS | text returned |

Offline pre-checks (existing image, before rebuild): py_compile ×5, registry exports,
lazy-import RuntimeError guard, `to_anthropic` (nullable/`required`/additionalProperties),
`_to_anthropic_messages` (text / tool_use / tool_result id pairing) — all PASS.

End-to-end API smoke: `POST /chat/stream` with `provider:"claude"` → SSE `session` →
JA `token` payload → `done`. PASS.

## Slice 2 — Frontend selector

| Criterion | Method | Result |
|---|---|---|
| Container lint/build | `docker compose build frontend` | PASS (Next build + TS check green, SiClaude import resolved) |
| Selector pill flips both ways (icon+label) | browser automation, screenshots | PASS — `OpenAI GPT-5.4 nano ⇄ Claude Sonnet 5`, SiClaude/BsOpenai swap, disabled while streaming |
| End-to-end via UI with Claude selected | browser automation + backend log correlation | PASS — brief-suggestion flow completed; two `POST /chat/stream` → `POST https://api.anthropic.com/v1/messages 200` (04:19:52, 04:20:47); JA suggestions populated the form |
| Default GPT regression | browser automation + backend log | PASS — pill on OpenAI → `POST https://api.openai.com/v1/chat/completions 200` (04:23:39) |
| IntentColumn segmented options | ground check | N/A — component not imported by any route (legacy); see implementation.md deviation log |

## Slice 3 — Infra config

| Criterion | Method | Result |
|---|---|---|
| Workflow contains ANTHROPIC vars + gpt-5.4-nano | rg on deploy-backend.yml | PASS (line 81: both vars present, gpt-4o gone) |
| git status lists all new files | `git status` before ship | PASS — anthropic_provider.py + both spec dirs listed untracked, all edits listed modified (2026-07-17) |

## Phase 7 gates

- `/security-review`: PASS, no findings (secret flow, logs, tool-arg flow, workflow line, dependency name all clean).
- Container YAML lint of both deploy workflows: PASS.
- Dependency gate: `anthropic` PyPI provenance verified (official, 0.117.0); no supply-chain scanner available in this environment — registry-existence + legitimacy fallback check recorded per CLAUDE.md §5.
- `/code-review` (xhigh workflow): **waived by user mid-run — not passed.** Two adopted findings from the partial run: (1) `deploy.yml` manual-fallback env-line drift — fixed pre-commit; (2) empty `ANTHROPIC_API_KEY` in a deployed env makes `get_provider` raise before the SSE stream starts → plain HTTP 500 on the claude path (openai unaffected) — accepted as a known edge for the window before the GitHub secret exists; graceful-error hardening deferred. Remaining unreviewed findings from the partial run mirror pre-existing openai_provider patterns (id synthesis, quota-error substring match).
