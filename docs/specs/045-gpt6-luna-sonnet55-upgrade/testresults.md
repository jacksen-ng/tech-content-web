# Test results — GPT-6 Luna and Claude Sonnet 5.5 upgrade

Run date: 2026-10-15. Runner: agent unless stated.

## Slice 1 — Provider compatibility and defaults

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Defaults are `gpt-6-luna` / `claude-sonnet-5-5` | assertion in backend container | PASS | provider defaults, `Settings` field defaults and effective local settings all print `gpt-6-luna claude-sonnet-5-5` |
| GPT-6 + GPT-5.6 parameter checks, older model keeps temperature | `python -m tests.test_openai_provider` (container) | PASS | `ALL 7 OPENAI-PROVIDER CHECKS PASSED` |
| Existing checks | `tests.test_tool_facts`, `tests.test_guided_steps` (container) | PASS | `ALL 6 TOOL-FACTS CHECKS PASSED`, `ALL 12 GUIDED-STEP CHECKS PASSED` |

## Slice 2 — Labels and config docs

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Labels exact; no stale active ids | scoped `git grep` | PASS | only hit: `backend/tests/test_openai_provider.py` (intentional GPT-5.6 rollback coverage) |
| Frontend build | `docker compose build frontend` | PASS | `Compiled successfully`, 12/12 static pages |

## Slice 3 — Verify and roll out

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Live probes, both models | scratchpad `probe_models.py` in backend container via real adapters | PASS | `gpt-6-luna`: text, stream, tool call + replay, strict JSON all PASS; `claude-sonnet-5-5`: same four PASS; `ALL PROBES PASSED` |
| Production `OPENAI_MODEL` updated | user-run script + `vercel env ls` + smoke turn | PENDING | owner: user (script), agent (verification) |
| Deployments Ready | Vercel inspection | PENDING | blocked on commit/push approval |
| Production labels + one turn per provider | browser | PENDING | after deploy |
| No key in tracked content / output | scoped secret review | PASS | diff scan for `sk-`/`sk-ant-`/populated key lines: 0 matches; `.env` ignored; probe output prints no keys |

## Phase 7 gate

- `/code-review medium`: one low finding: an untracked 0-byte `backend/probe_models.py` left behind
  by the probe's Docker bind mount inside `./backend:/app`. It must stay out of the commit; deleting it
  needs per-action approval. No correctness findings in the code change.
- `/security-review`: no HIGH/MEDIUM findings.

## Retrospect disposition

- phase 7 | slice 3 | probe bind-mount artifact `backend/probe_models.py` -> new lesson L-042. The
  artifact is excluded from the commit by explicit-path staging; its deletion awaits user approval.
