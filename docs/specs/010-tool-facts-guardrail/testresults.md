# Test Results — tool-facts guardrail (roadmap Phase 0)

- **Spec:** 010-tool-facts-guardrail
- **Date:** 2026-07-10
- **Status:** all criteria passed

## Test module (`python -m tests.test_tool_facts`, in-container)
| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1.1 | Rows well-formed (https source + ISO verified_at) | PASS | `PASS: check_rows_well_formed` |
| 1.2 | Critical attributions (Claude Code→Anthropic, Codex→OpenAI, Windsurf→Cognition, Devin→Cognition, Gemini CLI→Antigravity) | PASS | `PASS: check_critical_attributions` |
| 1.3 | Aliases resolve (OpenAI Codex→Codex, Codeium→Windsurf, Copilot→GitHub Copilot) | PASS | `PASS: check_aliases_resolve` |
| 1.4 | `TOOL_FACTS` name set == `_guess_tools` recognition (F5 drift guard) | PASS | `PASS: check_name_set_in_sync_with_guess_tools` |
| 1.5 | Block content (names+vendors, verified date, hedge wording, no blanket 「唯一の正解」) | PASS | `PASS: check_block_content` |
| 2.1 | All three prompts assemble with block + evidence empty | PASS | `PASS: check_all_prompts_assemble_with_block` → 6/6 checks passed |

## Wiring, runtime, build
| # | Criterion | Result | Evidence |
|---|---|---|---|
| 2.2 | Block passed at all call sites | PASS | `rg` → content_agent.py:91,146 + main_agent.py:530 (+ imports) |
| 2.3 | Runtime regeneration (evidence=None, web_search off), tool-comparison topic incl. Windsurf | PASS | real OpenAI call: `Claude Code（Anthropic）`, `Codex（OpenAI）`, `Windsurf（Cognition）`; tightened regex → no Claude→OpenAI, no Windsurf→Codeium-as-vendor, no Codex==Copilot |
| 2.4 | Backend Docker build passes | PASS | `docker compose build backend` → `backend Built` |

## Notes / deviations during verification
- First runtime assertion flagged a **false positive** (a list sentence "Claude Code（Anthropic）/
  Codex（OpenAI）/ Windsurf（Cognition）" tripped a too-crude Claude-Code+OpenAI co-occurrence check).
  The generated content was correct; the detection regex was tightened to bind vendor to tool.
- Observed a cosmetic nested-paren echo from the initial block line format
  (`（別名: …）（提供元: …（旧 …））`). Fixed by rendering `- {name}: 提供元は {vendor}。{definition}`
  and moving alias read-through into the hard rule. Re-verified: test module + runtime both clean.
- The `web_search`-gated grounding on the generate path (`main_agent.py:379`) remains unchanged —
  reconciliation is roadmap Phase 1 (separate spec).

## Gate (Phase 7)
- `/security-review`: no findings (input-free static data + prompt concatenation).
- `/code-review` (xhigh workflow, 15 agents): 6 findings, all addressed — F1 (over-hedge) reworded,
  F2 (stale docstring) fixed, F3 (evidence-priority) reworded, F4 (conversational prompt) implemented,
  F5 (guess_tools drift) guarded by test 1.4, F6 (recompute) memoized via `lru_cache`. Incremental
  changes since the review (main_agent wiring, test module, corrected facts) re-verified manually +
  by the test module rather than re-spending a full xhigh workflow.
