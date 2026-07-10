# Test Results — always-ground draft facts (roadmap Phase 1)

- **Spec:** 011-always-ground-draft-facts
- **Date:** 2026-07-10
- **Status:** all criteria passed

## Behavior
| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | `_workflow_evidence(web_search=False)` → `gather` with `max_serper=0`; returns non-null pack | PASS | spy recorded `max_serper` calls `[0, 5]`; both returns non-null |
| 2 | `_workflow_evidence(web_search=True)` → `gather` with `max_serper=5` | PASS | same spy → `5` |
| 3 | Workflow draft branch calls `_workflow_evidence` unconditionally (guard removed) | PASS | `rg "if web_search"` → no match in the workflow branch; call at main_agent.py:382 |
| 4 | Both `gather` call sites pass `web_search`-gated `max_serper` | PASS | main_agent.py:189 (chat) + :437 (workflow) both `_SERPER_MAX_RESULTS if web_search else 0` |
| 5 | Empty corpus → hedge language, no crash | PASS | `_build_evidence_block(EvidencePack(facts=[]))` contains `EVIDENCE_EMPTY_FACTS` |
| 6 | Backend imports + build | PASS | `import agents.main_agent` OK; `docker compose build backend` → `backend Built` |
| 7 | Real corpus-only gather (`max_serper=0`) returns a non-null pack with facts, no Serper | PASS | real `KnowledgeAgent.gather("Claude Code", max_serper=0)` → `facts=5, notes=''` (no Serper degrade note) — confirms web_search-off drafts now ground from corpus where they previously got `None` |

## Gate (Phase 7)
- `/security-review`: no findings (bool-gated int controlling grounding breadth; no new data-flow surface).
- `/code-review`: focused manual review of the 4-line single-file diff (correctness of the new
  required `web_search` param + its sole caller, module constant, Serper-skip on `max_serper=0`, and
  the no-crash hedge path on empty/None evidence) — no findings. The xhigh cloud workflow was not
  re-run for a 4-line mechanical change (disproportionate); available on request.

## Notes
- Local corpus had data (criterion 7 returned 5 facts), giving a real end-to-end confirmation that
  the `web_search=off` draft path now grounds. Serper gating verified via the spy's recorded
  `max_serper`, not network observation.
- spec-010 tool-facts guardrail unaffected (no shared code changed).
