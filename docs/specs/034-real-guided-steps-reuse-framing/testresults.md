# Test results — spec 034

Per L-006: a row is PASS/FAIL only after its method has actually run. All runtime checks ran in
the backend container (`docker compose run --rm -T backend …`), never on the host.

## Slice 1 — wording sweep
| Criterion | Method | Status | Evidence |
|---|---|---|---|
| Three popularity strings gone | container grep | PASS | `grep -rn 人気\|バズ\|viral\|popular backend/agents` → no matches |
| Wording valid JP, placeholders intact | container import+format | PASS | bg task bycwgee22: both user templates `.format()` OK |
| Backend imports | container import | PASS | `import agents.main_agent` + prompts/article_structure/workflow OK; 3 new symbols present |

## Slice 2 — real existing-content analysis
| Criterion | Method | Status | Evidence |
|---|---|---|---|
| Two different drafts → two different analyses citing content | live run (real openai) | PASS | verify_034: `ANALYSES_DIFFER: True`; A cites React/npm/Claude Code, B cites Cursor/CSV/省略 |
| Analysis names a reusable-practice dimension when missing | live run | PASS | both analyses list 環境/バージョン/日付/限界/再現/前提 |
| Non-quota error → static fallback | unit test | PASS | check_analysis_fallback_on_non_quota_error (log: "boom" → fallback) |
| Quota error → static fallback (option B) | unit test | PASS | check_analysis_fallback_on_quota_error (log: "429 …" → fallback, no raise) |

## Slice 3 — real outline + writing suggestions
| Criterion | Method | Status | Evidence |
|---|---|---|---|
| Two content_types → structurally different outlines | live run | PASS | verify_034: `OUTLINES_DIFFER: True`; troubleshoot=症状→再現→検証, tutorial=前提→手順1/2/3 |
| Exactly one LLM call for suggestions+outline | unit test | PASS | check_outline_support_single_call: generate_json=1, generate=0 |
| Non-quota/quota error → static fallback | unit test | PASS | check_outline_support_fallback_on_quota_error (429 → static pair) |
| Outline threaded into proposal payload | unit test | PASS | single_call check asserts outline non-empty; call site threads to proposal_payload |

## Cross-cutting
| Criterion | Method | Status | Evidence |
|---|---|---|---|
| No numeric quality/engagement score in new outputs | live run scan | PASS | verify_034: `NUMERIC_SCORE_HITS: []` across all 6 outputs |
| /code-review clean | Phase 7 | PASS (after fixes) | wf_339dd4d5-8f7 raised 7 findings; [1][2][4][6][7] fixed, [3] red-line guard added, [5] refuted (frontend loading exists). Phase 6 re-run 12/12 green |
| /security-review clean | Phase 7 | PASS | security sub-agent: "No high-confidence security findings" (json.loads safe; exc-only logging; prompt-injection excluded) |
| Red-line guard: forbidden score → static fallback | unit test | PASS | check_analysis_drops_forbidden_score + check_outline_support_drops_forbidden_score (log shows guard firing) |
| ProviderSwitch propagates (not swallowed) | unit test | PASS | check_analysis_reraises_provider_switch + check_outline_support_reraises_provider_switch |
| Outline without heading → static structure | unit test | PASS | check_parse_outline_support_non_heading_falls_back |
