# Testing — always-ground draft facts (roadmap Phase 1)

- **Spec:** 011-always-ground-draft-facts
- All commands run in Docker (never host Python), per CLAUDE.md §5.

## Slice 1 + 2 — grounding behavior
| # | Criterion | How verified |
|---|---|---|
| 1 | `_workflow_evidence(..., web_search=False)` calls `gather` with `max_serper=0` (no Serper), still returns corpus facts | in-container: monkeypatch/spy a stub `KnowledgeAgent` whose `gather` records the `max_serper` it was called with; drive `_workflow_evidence` (or assert via a fake) → recorded `max_serper == 0` |
| 2 | `_workflow_evidence(..., web_search=True)` calls `gather` with `max_serper=5` | same spy → recorded `max_serper == 5` |
| 3 | Workflow draft branch calls `_workflow_evidence` unconditionally (no `if web_search` guard) | `rg -n "if web_search" backend/agents/main_agent.py` shows the workflow draft branch no longer guards the evidence call; `_workflow_evidence` is invoked for `stage in {draft,rewrite}` regardless |
| 4 | Chat grounding-gate `gather` call passes `max_serper` gated by `web_search` | `rg -n "max_serper" backend/agents/main_agent.py` shows both call sites pass `_SERPER_MAX_RESULTS if web_search else 0` |
| 5 | Empty corpus → generation proceeds with hedge, no crash | in-container: stub `gather` returning an `EvidencePack` with `facts=[]`; assemble the generation prompt → contains `EVIDENCE_EMPTY_FACTS` / hedge, no exception |
| 6 | Backend imports + build | `docker compose run --rm -T backend python -c "import agents.main_agent; print('ok')"` and `docker compose build backend` |
| 7 | Runtime: `web_search=False` workflow draft yields a non-null EvidencePack (corpus) and spec-010 attributions still correct | in-container: call the workflow draft path (or `_workflow_evidence` + `generate_article`) with `web_search=False` on a Claude-Code topic; assert evidence is non-null and output has no wrong vendor attribution |

## Notes
- Prefer deterministic stub/spy checks for 1–5 (no network, no LLM); reserve one real call for 7.
- Serper is gated by `web_search`; with `web_search=False` no live web call is made — verify by the
  spy's recorded `max_serper`, not by network observation.
- Record results into `testresults.md` (Phase 6 output).
