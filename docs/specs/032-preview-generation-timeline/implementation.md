# Implementation — preview generation timeline

- **Proposed branch:** `feat/032-preview-generation-timeline` <!-- creating it is a git action, approved per-action at Phase 8 -->

## Event contract (decided here, additive to the SSE union)
New event kind `phase`, emitted only on the draft / rewrite generation path:

```
{ "type": "phase",
  "agent": "main" | "knowledge" | "content",
  "state": "active" | "done",
  "meta"?: { "sources"?: number, "chars"?: number } }
```

- `main`: emitted `active` then `done` back-to-back (deterministic setup; no blocking work).
- `knowledge`: `active` before `_workflow_evidence`; `done` after, with `meta.sources =
  len(_dedupe_sources(sources))`.
- `content`: `active` before `_generate_workflow_article`; `done` after, with `meta.chars =
  len(final_text)`.
- Ordering per turn: `session` → phase(main active,done) → phase(knowledge active) → phase(knowledge
  done) → phase(content active) → phase(content done) → `token`… → `propose` → `source`… → `done`.

## Slices

### Slice 1 — Backend: emit `phase` events on the draft / rewrite path
Touched surfaces → **tcw-backend**.
- `backend/agents/main_agent.py` — in `_stream_workflow`, the `elif stage in {"draft", "rewrite"} or
  mode == "draft":` branch only: yield `("phase", {...})` tuples around the two blocking calls exactly
  as in the ordering above. Count sources via the existing `_dedupe_sources(sources)` helper at the
  Knowledge boundary; use `len(final_text)` at the Content boundary. No other branch emits phases.
- `backend/api/routes/chat.py` — extend `_format_event` with a `phase` case:
  `body = {"type": "phase", **(payload if isinstance(payload, dict) else {})}`.
- `backend/api/schemas/chat.py` — add literals `PhaseAgent = Literal["main","knowledge","content"]`,
  `PhaseState = Literal["active","done"]`, a `PhaseMeta` model (`sources`/`chars` optional), and an
  `SsePhase` model (documentation + unit-test parity with the wire shape).
- Safe to ship alone: the current frontend `switch` has no `phase` case and no throwing default, so an
  unknown event is a silent no-op on old frontends.

### Slice 2 — Frontend: consume `phase` events and render the timeline
Touched surfaces → **tcw-frontend**.
- `frontend/lib/types.ts` — add `PhaseAgent`, `PhaseState`, `PhaseMeta` types; extend `SseEvent` with
  `| { type: 'phase'; agent: PhaseAgent; state: PhaseState; meta?: PhaseMeta }` (additive only). Add a
  runtime `GenerationPhase = { agent: PhaseAgent; state: PhaseState; meta?: PhaseMeta; at: number }`.
- `frontend/hooks/useChatStream.ts` — add `phases` state (`GenerationPhase[]`). Reset to `[]` on every
  draft send (in the `else` branch that already resets `draftOutput`/`sources`). Add
  `case 'phase':` → append `{ ...event, at: performance.now() }`. Return `phases`.
- `frontend/components/output/GenerationTimeline.tsx` — NEW. Props `{ phases: GenerationPhase[];
  workflow: WorkflowKind | null }`. Renders the three-row pipeline per design.md: node states from
  the received phases, descriptive Knowledge sub-steps + Content input chips (hardcoded per design),
  metrics from `meta`, per-step and overall elapsed from `at` timestamps + a rAF ticker. lucide-react
  `Check` for done nodes; spinner / pulse / indeterminate via CSS (Tailwind + `globals.css` tokens).
  Honor `prefers-reduced-motion`. `role="status" aria-live="polite"`.
- `frontend/components/output/OutputEditor.tsx` — add `phases` + `workflow` props; in the プレビュー
  tab replace the `isEmpty ? placeholder : article` binary with the three-way branch from design.md
  (`isStreaming && isEmpty` → `<GenerationTimeline>`; non-empty → article; else placeholder). Keep the
  existing streaming pill only as the empty-phases fallback inside the timeline component.
- `frontend/components/output/OutputColumn.tsx` — thread `phases` + `workflow` through to OutputEditor.
- `frontend/app/workspace/page.tsx` — pull `phases` from `useChatStream`; pass `phases={phases}` and
  `workflow={workflow}` into `<OutputColumn>`.

## Authorized Tier-2 actions
- Create the spec folder docs (done in Phase 2) and edit them.
- Edit the six code files above and add `GenerationTimeline.tsx`.
- Add/adjust a backend unit test asserting the `phase` emission order for a draft turn (if a fast test
  harness exists; otherwise verify via the docker SSE trace in testing.md).
- Run frontend build/lint and backend checks **inside containers** (L-001), recreating the container to
  observe UI (L-002).
- NOT authorized here (dead rules — per-action approval at Phase 8): creating the branch, any commit,
  any push, any delete.

## Deviation log
Mechanics-only changes that keep the approved intent (same feature; honest/robust mechanics). Most
were driven by the Phase-7 `/code-review` (xhigh) findings — 11 distinct, all addressed:
- **Knowledge sub-steps** changed from a stateful checklist (per-sub checkmarks + a frontend advance
  timer) to a **static descriptive list shown only while the step is active** — the per-sub completion
  was fabricated (not event-backed) and force-marked the conditional "Web を検索" step done even when
  `web_search` was off (review #2). Also removed the `web_search` identifier from copy → "必要に応じて
  Web を検索" (review #9), honoring CLAUDE.md §4 (no impl wording in UI).
- **Content input chip** "関連記事 3件" → "関連記事": the count 3 was hardcoded but the real related-
  article count is 0–3 and contradicted the live 件の出典 on the same screen (review #1).
- **Header counter** now `doneCount / total` (was `doneCount+1`), so content-active reads "2 / 3" not a
  misleading "3 / 3" (review #3).
- **~900 ms hold** added in `OutputEditor` (`TIMELINE_HOLD_MS`) so the completed pipeline — incl. the
  "約 N 字" chars metric and per-step durations — is actually visible before switching to the article;
  previously the timeline unmounted on the first token and that done-state / telemetry was never seen
  (review #4).
- **a11y:** the outer `aria-live` was dropped; a dedicated `sr-only role=status aria-live=polite`
  element now announces only the discrete step status, and the running timers are `aria-hidden`
  (review #5).
- **Reduced motion:** extracted a shared `frontend/hooks/usePrefersReducedMotion.ts`; the elapsed
  ticker no longer runs and the `OutputEditor` badge `animate-ping` is gated when reduced motion is
  requested (reviews #6, #7).
- **Workflow label correctness:** added `draftWorkflow` to `useChatStream` (set from the draft send's
  `req.workflow`); the timeline now labels the workflow the draft was actually generated with instead
  of the page-local tab selection (review #8).
- **Backend:** `_dedupe_sources(sources)` is computed once into `deduped_sources` and reused for the
  knowledge-done meta count and the source-emit loop (review #11).
- Removed the now-unused `gt-blink` keyframe from `globals.css`.

New files beyond implementation.md's original plan: `frontend/hooks/usePrefersReducedMotion.ts`
(shared reduced-motion hook). Same approved intent; recorded here per Phase 5.
