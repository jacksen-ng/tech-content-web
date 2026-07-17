# docs/

Human-readable reference documentation — deeper and more narrative than the `.claude/skills/`. These are **not auto-loaded**; open the relevant one when a task needs detail beyond a skill. English (project doc convention).

## Files

| File | Covers |
|---|---|
| `backend-structure.md` | Backend architecture; §11b has per-source crawler mechanics; §5 GCS layout |
| `api-chat-plan.md` | The API + chat contract (routes, SSE envelope, modes, rate-limit policy) |
| `deployment-gcp.md` | Full GCP deploy walkthrough (companion to `scripts/bootstrap-gcp.sh`) |
| `agent-grounding-style-plan.md` | KnowledgeAgent grounding + StyleAgent sidecar design (draft always grounds; `web_search=false` = corpus-only, no live web — spec 011) |
| `research-informed-improvement-roadmap.md` | Phased product plan (Phase 0 tool-facts guardrail / Phase 1 always-ground shipped as specs 010/011; Phases 2–5 planned) |
| `frontend-design.md` | Frontend UX / visual design notes |
| `frontend-structure.md` | Frontend component / file structure |

Keep these updated when the architecture changes — they are the canonical long-form source the skills summarize.
