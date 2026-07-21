# Requirement — preview generation timeline

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 032-preview-generation-timeline

## Problem / why now
When a user generates or rewrites an article in `/workspace`, the right editor column shows only a
single pinging "生成中" pill while the backend runs. That wait is long: the draft / rewrite path in
`MainAgent._stream_workflow` runs two blocking steps in sequence — `_workflow_evidence`
(`KnowledgeAgent.gather`) then `_generate_workflow_article` (`ContentAgent.generate_article`) — and
only *after* both finish does it stream the finished text as `token` events. During those tens of
seconds the frontend receives nothing, so the user cannot tell whether the system is stuck. We want
to fill that silent window with a progress timeline that shows which agent step is running now, then
have it disappear the moment the article starts arriving. The target UI is locked in artifact v3
(`https://claude.ai/code/artifact/4dd4ff0c-9492-4d17-a966-0190cb8e1f94`).

## In scope
- A new SSE event type (`phase`) emitted at the agent-step boundaries of the draft / rewrite path in
  `_stream_workflow`, carrying the agent identity, its state (active / done), and real done-metrics.
- A frontend `GenerationTimeline` component rendered inside the preview area while a draft / rewrite
  generation is running and the editor is still empty; it lists the real pipeline steps
  (Main 準備 → Knowledge 根拠収集 → Content 本文生成) with per-step state, descriptive sub-steps,
  input chips, real metrics (出典件数 / 約字数 / 経過秒), and an overall elapsed timer.
- The timeline disappears and the finished article renders in the same place the instant the first
  `token` fills the editor (per the user-approved "完全消失" decision).
- Backward compatibility: if no `phase` events arrive (old backend), the existing streaming pill
  behaviour is preserved — the new UI is purely additive.
- All new user-facing copy in Japanese; no emoji (lucide-react for any icon).

## Out of scope
- The free-chat `generate_article` tool path in `MainAgent.stream` (explore / optimize chat modes) —
  it renders in the left chat column, not the editor. Flagged as future work.
- Real per-sub-step backend events for the Knowledge phase — the corpus / web / availability
  sub-steps stay a frontend descriptive affordance (user-approved). `KnowledgeAgent.gather` is not
  modified.
- Switching Content generation to true token streaming (`provider.stream`) — the blocking-then-flood
  behaviour is unchanged; only visibility is added.
- Any engagement score, predicted likes, or numeric quality/critique surface.
- The left workflow column (spec 006 owns that surface) and its brief / outline / analyze progress.
- Mobile-specific layout work beyond the responsive rules the artifact already carries.
- New dependencies.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** New `GenerationTimeline.tsx` under `components/output/`. `OutputEditor.tsx` preview
  tab gains a three-way branch: `isStreaming && editor empty` → timeline; editor non-empty → article
  (existing ReactMarkdown); not streaming & empty → existing EDITORIAL CANVAS placeholder. New
  `phases` state in `useChatStream` (reset on each draft send, appended on `phase` events), threaded
  through `OutputColumn` → `OutputEditor` → `GenerationTimeline`. Reuses the workspace design tokens
  already in `globals.css`. Respects `prefers-reduced-motion`; timeline region is `aria-live=polite`.
- **Backend/API:** `_stream_workflow` emits `phase` events ONLY in the `stage in {draft, rewrite}` /
  `mode == draft` branch, at step boundaries: Main (active+done, instant/deterministic), Knowledge
  (active → `gather` → done with `meta.sources`), Content (active → `generate_article` → done with
  `meta.chars`). `chat.py:_format_event` serialises the new kind; `schemas/chat.py` documents it via a
  new `SsePhase` model. The 5-agent loop’s behaviour is otherwise unchanged. **Quality-number red line
  holds:** the only numbers rendered are process metrics that trace to real values — `meta.sources` =
  `len(_dedupe_sources(sources))`, `meta.chars` = `len(final_text)`, elapsed = frontend wall-clock —
  none are quality/critique scores, none are fabricated.
- **Data/DB:** n/a. No crawler, source, GCS, analyzer, or persistence change.
- **Cross-cutting:** No new package (React + existing lucide-react + existing SSE plumbing). Scope
  stays within AI-coding article support. Additive SSE event keeps `lib/types.ts` "additive only".
  Blast radius limited to the `/workspace` right column during draft / rewrite generation.

## Acceptance criteria
1. During a `新規生成` (draft) generation, the preview area shows a timeline with three steps in order
   — Main 準備 → Knowledge 根拠収集 → Content 本文生成 — advancing from 待機 → 実行中 → 完了 as the
   backend progresses.
2. During an `改善` (rewrite) generation, the same timeline shows with rewrite-specific copy
   (改善版を生成) and the `既存本文` input chip on the Content step.
3. The Knowledge step, while active, shows its descriptive sub-steps; on done it shows the real source
   count from `meta.sources`. The Content step, on done, shows the real character count from
   `meta.chars`. Each completed step shows its elapsed seconds.
4. The instant the first `token` arrives and the editor becomes non-empty, the timeline disappears and
   the finished article renders in the same preview area.
5. No `phase` events are emitted (and no timeline shows) for the `brief_suggest` / `outline` /
   `analyze` stages, nor for free-chat generation.
6. With `prefers-reduced-motion: reduce`, no spinner / pulse animation runs; the timeline still shows
   correct per-step state.
7. Existing behaviour is intact: `token` / `source` / `propose` / `done` handling, the copy / save /
   regenerate controls, and the compare-original panel all still work; an old backend that emits no
   `phase` events still streams normally via the existing pill.
8. No dependency manifest change and no numeric quality surface is added.

## Delegated decisions
- **Scope = draft / rewrite only** (user picked "仅 draft/rewrite（推荐）"): backend change confined to
  `_stream_workflow`; free-chat path is future work.
- **Knowledge sub-steps = frontend descriptive affordance** (user picked "前端描述性点亮（推荐）"):
  backend emits phase-level events only; `gather()` is untouched; sub-steps carry no fabricated numbers.
- **After done = timeline fully disappears** (user picked "完全消失（推荐）"): no collapsible
  "工程を見る" re-open surface in v1.
- Switch signal = editor emptiness (inferred from code: backend emits Content-done before any token,
  so the editor stays empty through the whole pipeline and fills only at the flood) — recorded as an
  implementation-level delegated decision.

## Open questions
None.
