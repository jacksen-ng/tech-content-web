# Testing — tool-facts guardrail (roadmap Phase 0)

- **Spec:** 010-tool-facts-guardrail
- All commands run in Docker (never host Python), per CLAUDE.md §5.

## Slice 1 + 3 — facts module and the test module
| # | Criterion | How verified |
|---|---|---|
| 1.1 | Rows well-formed: non-empty name/vendor/definition, `https://` source, ISO `verified_at` | `docker compose run --rm -T backend python -m tests.test_tool_facts` → `PASS: check_rows_well_formed` |
| 1.2 | Critical attributions: Claude Code→Anthropic, Codex→OpenAI, Windsurf→Cognition, Devin→Cognition, Gemini CLI mentions Antigravity | `PASS: check_critical_attributions` |
| 1.3 | Aliases resolve (OpenAI Codex→Codex, Codeium→Windsurf, Copilot→GitHub Copilot) | `PASS: check_aliases_resolve` |
| 1.4 | `TOOL_FACTS` name set == `_guess_tools` recognition (F5 drift guard) | `PASS: check_name_set_in_sync_with_guess_tools` |
| 1.5 | Block content: all names+vendors, verified date present, hedge wording present, no blanket 「唯一の正解」 | `PASS: check_block_content` |

## Slice 2 — prompt wiring (always-on, all three prompts)
| # | Criterion | How verified |
|---|---|---|
| 2.1 | Block present in generation, advice, AND `MAIN_SYSTEM_PROMPT` with `evidence_block=''` | `PASS: check_all_prompts_assemble_with_block` (asserts Claude Code / Anthropic / Cognition in each) |
| 2.2 | `content_agent` + `main_agent` pass the block at all call sites | `rg -n "tool_facts_block" backend/agents/content_agent.py backend/agents/main_agent.py` → content_agent:91,146 + main_agent format call |
| 2.3 | **Runtime regeneration** on tool-comparison topic (evidence=None, web_search off) → no wrong attribution | `docker compose run --rm -T backend python` calling `ContentAgent.generate_article(topic='AI コーディングツールの比較…', evidence=None)`; assert output does not attribute Claude Code to OpenAI and does not equate Codex with Copilot |
| 2.4 | Backend Docker build passes | `docker compose build backend` → `backend Built` |

## Notes
- 2.3 is one real LLM call — the observable end-to-end check. Stochastic: a pass is evidence and the
  output is also read by eye; on flake, re-run up to 2× and record all attempts (circuit breaker).
- No test performs live source fetching — sources were web-verified at the gate and recorded in
  implementation.md; the test asserts each row *carries* a well-formed source + date.
- Record results into `testresults.md` (Phase 6 output).
