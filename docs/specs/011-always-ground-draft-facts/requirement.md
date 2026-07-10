# Requirement — always-ground draft facts (roadmap Phase 1)

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 011-always-ground-draft-facts
- **Realizes:** `docs/research-informed-improvement-roadmap.md` → Phase 1 ("Reconcile factual grounding policy").
- **Decision:** roadmap Option **A** (always ground factual draft claims), user-approved 2026-07-10.

## Problem / why now
The grounding plan (`docs/agent-grounding-style-plan.md:34`, the approved intent) states: "draft
generation always needs grounding regardless of `web_search`" and "never overrides an explicit
`web_search=false`". The reconciled reading: **draft always grounds from the local corpus (free);
`web_search=false` means no live web (Serper), not zero grounding.**

The live code honors this on the **chat path** (`_should_ground`, `main_agent.py:588` → draft/optimize
always ground) but **violates it on the guided-writing workflow path** (`_stream_workflow`,
`main_agent.py:379`), which gathers evidence only when `web_search=True`. The guided-writing workflow
is the primary article-generation surface, so the most-used path ships drafts with zero grounding
when the search toggle is off — an intent-vs-code bug (L-004). This is the durable complement to the
spec-010 tool-facts guardrail: tool vendors are locked; versions / releases / availability / other
facts should be grounded, not left to the model.

## In scope
- **Workflow draft path:** always gather evidence for `stage in {draft, rewrite}` / `mode == draft`,
  regardless of `web_search`. Corpus retrieval always; Serper (live web) only when `web_search=True`.
- **Chat path consistency:** the existing always-ground-for-draft behavior stays, but Serper is
  likewise gated by `web_search` (corpus always, live web only when toggled) so `web_search=false`
  has one consistent meaning across both paths.
- **Empty-evidence behavior:** reuse the existing hedge machinery (`EVIDENCE_EMPTY_FACTS`,
  `EVIDENCE_RECENCY_HEDGE`) — no new failure design.

## Out of scope
- No change to the tool-facts guardrail (spec-010), the availability judging, or `FactItem` shape.
- No new UI component or copy — source chips already render in draft mode via the existing
  `SourcesList` / SSE `source` events (grounding plan line 27). No `design.md`.
- No change to `_FACT_TRIGGERS`, the 30-day recency window, or chat/explore gating (those already
  respect `web_search`).
- No new dependency; no Serper quota-policy change (its existing graceful-degrade stays).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** no new surface. User-visible effect: web_search-off drafts will now show
  corpus-derived source chips where before they showed none (desirable traceability; reuses the
  existing draft `SourcesList`).
- **Backend/API:** `agents/main_agent.py` — `_stream_workflow` calls `_workflow_evidence`
  unconditionally; `_workflow_evidence` takes `web_search` and passes `max_serper` (5 when on, 0 when
  off) to `KnowledgeAgent.gather`; the chat-path `gather` call (line 185) passes the same
  `web_search`-gated `max_serper`. No API contract change, no schema change, no change to the 5-agent
  wiring or tool gating.
- **Data/DB:** n/a. Corpus retrieval reads the existing LibraryIndex; no crawler/GCS change.
- **Cross-cutting:** within the vertical; blast radius = grounding call in two methods; corpus
  grounding is free (no added Serper cost when web_search off); a small latency for corpus retrieval
  on drafts that previously did none. Quality-number red line untouched.

## Acceptance criteria
1. With `web_search=False`, a workflow draft (`generate_new` and `improve_existing`) now produces a
   non-null `EvidencePack` from corpus (was `None` before), and makes **no** Serper call.
2. With `web_search=True`, a workflow draft grounds from corpus **and** Serper (unchanged behavior).
3. The chat draft/optimize path grounds from corpus with `web_search=False` and adds Serper only with
   `web_search=True`.
4. When corpus yields no facts, generation proceeds with the existing hedge language (no crash).
5. No regression to the spec-010 tool-facts guardrail (vendor attributions still correct).

## Delegated decisions
- Serper limit expressed as `5 if web_search else 0` (matches the current `gather` default).
- Apply the Serper-gating to the chat path too for one consistent `web_search=false` meaning.

## Open questions
<none>
