# Implementation — always-ground draft facts (roadmap Phase 1)

- **Spec:** 011-always-ground-draft-facts
- **Proposed branch:** `fix/always-ground-draft` (branch creation is a git action — per-action approval)
- **Touched surfaces (Routing):** tcw-backend — `agents/main_agent.py` only.

## Slice 1 — gate Serper by web_search, ground corpus always (workflow path)
`agents/main_agent.py`:
- Add a module constant `_SERPER_MAX_RESULTS = 5` (readability; matches `gather`'s current default).
- `_workflow_evidence(...)`: add `web_search: bool` parameter; call
  `self._knowledge.gather(query=query, publisher_hint=publisher, max_serper=(_SERPER_MAX_RESULTS if web_search else 0))`.
  (`KnowledgeAgent.gather` already skips Serper when `max_serper == 0`, so corpus-only is free.)
- `_stream_workflow` draft branch (`elif stage in {"draft", "rewrite"} or mode == "draft":`): remove
  the `if web_search:` guard so `_workflow_evidence(..., web_search=web_search)` is called
  unconditionally. Evidence is `None` only if the gather itself raises (existing try/except in
  `_workflow_evidence` already returns `None` and logs on failure → generation falls back to hedge).

## Slice 2 — same web_search meaning on the chat path
`agents/main_agent.py` `stream` (grounding gate, ~line 185): pass the gated limit to the existing
call — `self._knowledge.gather(query=message, publisher_hint=publisher, max_serper=(_SERPER_MAX_RESULTS if web_search else 0))`.
`_should_ground` is unchanged (draft/optimize still always ground; chat/explore still require
`web_search`). Net effect: `web_search=false` now means corpus-only (no live web) consistently on
both paths; `web_search=true` is unchanged.

## What is deliberately NOT changed
- `KnowledgeAgent.gather` / `_corpus_hits` / `_serper_hits` / availability judging — untouched.
- `_FACT_TRIGGERS`, recency window, tool gating, SSE envelope, `FactItem` shape — untouched.
- Frontend — untouched (existing draft `SourcesList` renders the now-more-frequent source events).

## Deviation log
<record any mid-flight deviation that keeps the approved intent here>
