# Test results — preview generation timeline

Run at Phase 6. PASS/FAIL only after the stated method actually ran (L-006); everything else is
PENDING with an owner. Container-based per L-001/L-002 (Docker daemon started for this run).

## Slice 1 — Backend

| # | Criterion | Method | Status | Evidence |
|---|---|---|---|---|
| 1 | `phase` order main→knowledge→content, active before done | live SSE trace (needs LLM key + running backend) | **PENDING** (owner: user / follow-up `/run`) | source-order asserted instead — see #6 |
| 2 | `knowledge done` has `meta.sources`, `content done` has `meta.chars` | in-container `_format_event` + schema check | **PASS** | `BACKEND_CHECK_PASS`: `_format_event("phase", {...chars:1850})` → `{"type":"phase","agent":"content","state":"done","meta":{"chars":1850}}` |
| 3 | rewrite turn emits same phase sequence | code path is shared (`stage in {draft,rewrite}` branch) | **PASS (by construction)** | single branch emits phases for both; confirmed in `_stream_workflow` source |
| 4 | non-draft stages emit NO phase events | code review of branch placement | **PASS** | phase yields live only inside the `draft/rewrite` branch; brief_suggest/outline/analyze branches untouched |
| 5 | existing token/propose/source/done still emit | code review | **PASS** | common tail (`_chunk_for_stream`, propose, `_dedupe_sources`, done) unchanged |
| 6 | `SsePhase` matches wire shape + phase yields wired in order | in-container schema round-trip + `inspect.getsource` order assert | **PASS** | `BACKEND_CHECK_PASS`: `SsePhase(...).model_dump()` round-trips; `main`/`knowledge`/`content` yields + `len(final_text)` + `_dedupe_sources(sources)` present; knowledge index < content index |
| — | Backend image builds | `docker build ./backend` | **PASS** | `RESULT: BACKEND_BUILD_PASS` |

## Slice 2 — Frontend

| # | Criterion | Method | Status | Evidence |
|---|---|---|---|---|
| 1 | draft: 3-step timeline advances 待機→実行中→完了 | browser `/run` a generate | **PENDING** (owner: user / follow-up `/run` in running app) | — |
| 2 | timeline disappears + article renders on first token | browser observation | **PENDING** (owner: user / follow-up `/run`) | switch logic (`isStreaming && value empty`) verified by reading; runtime obs pending |
| 3 | knowledge done shows 件の出典; content done shows 約N字 | browser observation | **PENDING** (owner: user / follow-up `/run`) | metric wiring from `meta` type-checks; runtime obs pending |
| 4 | 改善 shows rewrite copy + 既存本文 chip | browser observation | **PENDING** (owner: user / follow-up `/run`) | `buildSteps(improve_existing)` verified by reading |
| 5 | non-draft actions show NO timeline | browser observation | **PENDING** (owner: user / follow-up `/run`) | gated by `activeMode==='draft'` + empty phases; verified by reading |
| 6 | prefers-reduced-motion disables animation | toggle + browser | **PENDING** (owner: user / follow-up `/run`) | `usePrefersReducedMotion` gates all decorative classes; verified by reading |
| 7 | backward-compat: zero phase events → fallback, no crash | reasoning + code | **PASS (by construction)** | `phases.length===0` early-returns the `生成中` pill; no throwing default in the `phase` switch case |
| 8 | `npm run lint` / `npm run build` pass in container | `docker build --target builder ./frontend` | **PASS** | `RESULT: FRONTEND_BUILD_PASS`; `✓ Compiled successfully in 5.1s`, static pages generated |
| 9 | L-010 JP punctuation full-width | codepoint grep on `GenerationTimeline.tsx` | **PASS** | grep found no half-width `()`/`:` adjacent to JP text; `（web_search 時）` full-width |
| 10 | L-005 new files tracked | `git status --short` | **PASS** | lists `GenerationTimeline.tsx` + `docs/specs/032-*` (untracked, correctly shown) |

## Phase 7 gate + re-verify (after code-review fixes)
- `/code-review` (workflow, xhigh, 20 agents): 15 verified findings → 11 distinct, 0 refuted. All 11
  addressed (see implementation.md deviation log). Dominant theme — timeline asserting process facts
  not backed by runtime data — logged to `.claude/state/retrospect-queue.md` for Phase 9.
- Re-verify after fixes (container): **PASS** — frontend `RESULT: FRONTEND_BUILD_PASS` +
  `✓ Compiled successfully in 5.4s` (rewritten component + shared hook + wiring type-check clean);
  backend `BE_BUILD_OK` + `BACKEND_CHECK_PASS` (schema/serialization/phase-wiring re-confirmed +
  `_dedupe_sources` computed exactly once).
- Post-fix static re-checks: **PASS** — L-010 (no half-width punctuation in new copy), `web_search`
  identifier removed from UI, hardcoded `関連記事 3件` count removed.

## Summary
- Verified now (container / static): frontend build + tsc (twice, incl. post-fix), backend schema +
  serialization + phase wiring/order + single-dedupe, backward-compat by construction, L-005, L-010,
  and the code-review gate with all findings fixed and re-verified.
- PENDING (needs running app + LLM key + browser): the live SSE ordering trace and the on-screen
  behaviour of the timeline (advance → vanish → article), rewrite copy, non-draft absence, and
  reduced-motion. Owner: user, or a follow-up `/run` once the app is up with working provider keys.
