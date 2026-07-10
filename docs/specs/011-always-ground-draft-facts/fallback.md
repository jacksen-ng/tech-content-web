# Fallback — always-ground draft facts (roadmap Phase 1)

- **Spec:** 011-always-ground-draft-facts

## Blast radius
Two call sites in `agents/main_agent.py` (`_workflow_evidence` + its workflow call site, and the
chat grounding-gate `gather` call). No schema, route, dependency, or frontend change. The change
only widens WHEN corpus grounding runs and gates Serper by `web_search`.

## Detection signals
- Workflow drafts with `web_search=off` still show no sources (fix ineffective), OR Serper is called
  when `web_search=off` (gating wrong) — watch the `knowledge_agent` / grounding logs and the
  Serper request count.
- Latency regression on drafts (corpus retrieval now always runs) beyond a small increment.
- `TypeError` on `_workflow_evidence` — a call site not updated for the new `web_search` param.
- Serper quota consumed faster than before (should be equal or lower — Serper now gated off when
  web_search is off).

## Rollback procedure
1. **Fast revert:** re-add the `if web_search:` guard around the workflow `_workflow_evidence` call
   and drop the `max_serper` args → restores prior behavior. Small, localized.
2. **Full revert:** `git revert` the commit range (each git action is per-action approval — dead rule).
3. No data reversal (no persistence touched). Redeploy the previous backend Cloud Run revision via
   the deploy-backend workflow only if the change was already deployed.

## Residual risk
Corpus is the 6 crawled publishers (Anthropic / OpenAI / Google); for off-corpus topics with
`web_search=off`, corpus grounding may be thin → the existing hedge language carries it. That is the
intended trade of Option A (respect the toggle) and is acceptable; users who want live facts toggle
`web_search` on. The tool-facts guardrail (spec-010) still covers tool vendor attribution regardless.
