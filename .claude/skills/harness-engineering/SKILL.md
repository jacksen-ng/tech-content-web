---
name: harness-engineering
description: Orchestration entry point for tech-content-web. Use this skill at the START of any non-trivial feature request, change, or multi-step task ("帮我做…", "实现…", "加一个…", "改一下…", refactors, deploys). It runs a closed-loop workflow — intake guardrails, planning with a sprint contract, on-demand loading of the right domain skill(s), implementation, verification, and a quality/security gate — so long-running work stays scoped, safe, and aligned with the user's hard rules. Routes to tcw-frontend / tcw-backend / tcw-cloud-infra / tcw-data-knowledge / tcw-db and reuses /code-review, /security-review, /verify, /run, /git-commit.
---

# Harness Engineering — Orchestrator

This skill is the harness around long-running work in `tech-content-web`. The detailed project context lives in five domain skills loaded on demand (progressive disclosure), so CLAUDE.md stays thin. This file holds the workflow, the routing table, and the always-on guardrails.

Guiding idea (from Anthropic's harness-design and OpenAI's harness-engineering writeups): the harness is a first-class engineering artifact. Every step below encodes an assumption about what the model should not do unsupervised — task scoping, self-evaluation, irreversible actions. Prune steps that stop earning their keep.

**Ground before trust (load-bearing).** The domain skills are a *map* — intent, locked decisions, and a point-in-time snapshot of structure. The *code* is the territory. File paths, function names, signatures, and structures in any skill MAY be stale. Whenever a task depends on a specific piece of code, verify it against the live repo before acting (see Phase 3.5). If reality contradicts a skill, the **code wins** — proceed on the code and fix the skill.

## The closed loop

Run these phases in order. Do not skip the gate phases (5–7) on any change that touches code.

### Phase 1 — Intake (guardrail checklist)

Before planning anything, run this checklist out loud (one line each):

1. **Domain scope (hard).** Is the request within AI coding / vibe coding / harness engineering? If it drifts outside (new topic vertical, new data source beyond the locked five, general-purpose features), STOP and flag the scope conflict before implementing. The thesis depends on the narrow scope.
2. **Open decisions.** Does it touch an unresolved decision (Performance-Prediction framing; Audience-Fit target)? If yes, present 2–3 options with tradeoffs and WAIT — never decide unilaterally.
3. **Irreversible actions.** Does it involve git (commit/push/merge/rebase/reset/branch switch) or any delete/overwrite? If yes, mark it "requires explicit approval" now; you will stop for approval in Phase 7. Approval is per-action, never assumed from a prior turn.
4. **Quality-number red line.** Will the change surface any numeric quality claim in the UI? If so, it MUST trace to a computed dataclass from `backend/analyzer/` (e.g. `BlogFeatures`). If the metric does not exist, raise a gap — do not fabricate. (Sole carve-out: `FactItem.availability`, which must always ship with `availability_confidence` + `source_url`.)

### Phase 2 — Plan (sprint contract)

- Decompose into the smallest shippable slices. One feature per slice — do not attempt the whole thing in one pass (long monolithic builds lose coherence).
- Write a **sprint contract**: 2–4 bullets of explicit, testable success criteria for this slice. Confirm with the user before coding when the design has more than one defensible answer (per the repo's "propose options before implementing" rule).
- Decide which domain skill(s) to load (see routing table). Note them explicitly.

### Phase 3 — Dispatch (load domain context on demand)

Load only the domain skill(s) the task hits. This is the context-saving move — do not pull all project context for a localized change. A full-stack change loads two skills (e.g. tcw-frontend + tcw-backend); a CORS fix loads only tcw-cloud-infra.

### Phase 3.5 — Ground (verify context against live code — verify-on-touch)

Insurance against acting on a stale skill. Trigger this **only when the task depends on specific code** (you are about to edit, call, or cite a file / function / signature / structure). Pure-intent tasks (e.g. "is this in scope?") skip it.

- **Narrow ("I'm about to change this one file")** → `Read` the file's current state before editing. Never edit from memory of how a skill described it.
- **Broad ("where is X implemented?", "what does this subsystem look like now?")** → spawn the **Explore** subagent (read-only fan-out search). It scans and returns the conclusion, so the supplementary context lands without flooding the main window. Use the skill's "Ground-truth anchors" list as the starting paths.
- **Uncertain a cited symbol/path still exists** → `Grep` for it before relying on it.

**Drift handling (code wins + auto-update):** if the live code contradicts what the loaded skill claims, proceed on the basis of the code, note the drift in the report, and **update the affected skill's SKILL.md** to match reality (this is a doc fix, not a git action — no approval needed; do NOT also commit it — committing still goes through Phase 7). Keep the map current so the next task starts from truth.

### Phase 4 — Implement

Follow the locked coding conventions: no inline comments (docstrings fine), snake_case Python / camelCase TS, f-strings only, 4-space Python / 2-space TS, preserve existing architecture (no opportunistic refactors — propose those separately). Demo-readiness over elegance: when trading "clean abstraction" vs "ships sooner and feels good," pick the latter.

### Phase 5 — Verify (separate generation from evaluation)

Do NOT let the same context that wrote the code judge it "done." Run `/verify` or `/run` to observe real behavior, or run the relevant tests. Report failures with their output; never claim verified without having actually run something.

### Phase 6 — Quality & Security gate

In order, on any code change:
1. `/code-review` — correctness + reuse/simplification.
2. `/security-review` — pending-changes security pass (secrets discipline: never log full keys; mask all but last 4).
3. If a Dockerfile / compose file changed: lint it (`hadolint`, a `docker build` dry run, `docker compose config`). Run such tooling inside a container, never via host pip/global installs.
Re-confirm the Phase-1 quality-number red line held in the actual diff.

### Phase 7 — Report & approval

Summarize what changed and what was verified (faithfully — skipped steps stated as skipped). For anything marked irreversible in Phase 1 (git / delete / overwrite), STOP and ask for explicit approval before executing. Use `/git-commit` only after approval.

## Routing table

| Task surface | Load skill | Examples |
|---|---|---|
| UI, components, streaming render, onboarding, editor | **tcw-frontend** | page.tsx, IntentColumn/OutputColumn, SSE mirroring, Tailwind, onboarding modal |
| FastAPI routes, the 5-agent loop, provider abstraction, tools, grounding gate | **tcw-backend** | /chat/stream, MainAgent, GeminiProvider/OpenAI, tool gating, KnowledgeAgent |
| Cloud Run, deploy workflows, CORS, GCS buckets, Secret Manager | **tcw-cloud-infra** | deploy-*.yml, CORS allow-list, min-instances, secrets |
| Data sources, crawler, GCS raw layout, analyzer contracts, 3-axis quality | **tcw-data-knowledge** | crawler Job, the 5 locked sources, BlogFeatures, style sidecars |
| Relational persistence (deferred in v1) | **tcw-db** | Cloud SQL connector, pooling, IAM auth — load only when DB work is actually requested |

Cross-cutting tasks load multiple. When unsure which, prefer loading one and expand rather than loading all.

## What this skill does NOT do

It does not reimplement review, verification, or commit logic — it sequences the existing skills (`/code-review`, `/security-review`, `/verify`, `/run`, `/git-commit`, `/vibe-coding`). Keep it as an orchestration contract; if a phase stops adding value as models improve, prune it.
