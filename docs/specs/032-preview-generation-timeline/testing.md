# Testing — preview generation timeline

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.
Frontend build/lint and app runs happen inside containers (L-001/L-002). Results recorded in
`testresults.md` as PENDING until each method actually runs (L-006).

## Slice 1 — Backend: `phase` events on the draft / rewrite path
- [ ] A `draft` turn emits `phase` events in order: main(active,done) → knowledge(active,done) →
  content(active,done), each `active` before its `done` — verify via docker: run the backend image,
  `curl -N` POST `/chat/stream` with a `mode:"draft", workflow:"generate_new", stage:"draft"` body and
  grep the SSE lines for `"type":"phase"`, checking order.
- [ ] `knowledge done` carries `meta.sources` (integer) and `content done` carries `meta.chars`
  (integer > 0) — inspect the same SSE trace.
- [ ] A `rewrite` turn (`workflow:"improve_existing", stage:"rewrite"`) emits the same phase sequence —
  second curl with a rewrite body + `existing_content`.
- [ ] Non-draft stages emit NO `phase` events — curl with `stage:"outline"` and `stage:"brief_suggest"`;
  assert zero `"type":"phase"` lines.
- [ ] Existing events still emit: the draft trace still contains `token`, `propose`/`source` (as
  applicable), and a terminating `done` — inspect the same trace.
- [ ] `schemas/chat.py` `SsePhase` matches the wire shape — run the backend schema/unit test in the
  container (or a one-off `docker run -i` python asserting `SsePhase(**sample).model_dump()` round-trips).

## Slice 2 — Frontend: consume + render the timeline
- [ ] During a `新規生成` generation the preview shows the 3-step timeline advancing 待機 → 実行中 →
  完了 in order — `/run` the frontend in docker, drive a full generate, observe.
- [ ] The timeline disappears and the article renders in the same area the instant the first token
  arrives (editor becomes non-empty) — observe the transition in the same run.
- [ ] Knowledge done shows the real `件の出典` count and Content done shows the `約 N 字` count from the
  event metas (cross-check against the source pills / final article length) — observe.
- [ ] `改善` generation shows rewrite copy (`改善版を生成`) and the `既存本文` input chip — drive an
  improve-existing generation and observe.
- [ ] Non-draft actions (`ブリーフ候補を作る` / `構成案を作る` / `分析する`) show NO timeline — click each
  and confirm the preview is unchanged.
- [ ] `prefers-reduced-motion: reduce` disables spinner/pulse/sweep but keeps correct state — toggle the
  OS/devtools setting and re-drive a generate.
- [ ] Backward-compat: streaming with zero `phase` events shows the fallback `生成中` state, not a blank
  box — reason from code +, if feasible, a manual event-suppression check.
- [ ] `npm run lint` and `npm run build` pass in the container (L-001) — run in the frontend container.
- [ ] L-010: new JP copy uses full-width punctuation (（） ： 、 。) consistent with the codebase — run a
  codepoint grep over `GenerationTimeline.tsx` for half-width `(` `)` `:` in JP strings.
- [ ] L-005: `git status` lists the new `GenerationTimeline.tsx` and the `docs/specs/032-*` files before
  the slice is called shippable — run `git status --short`.
