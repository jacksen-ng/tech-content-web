# Testing — silent internal prompts

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Frontend send options
- [x] Silent send option does not append a user message — verify via source read and browser DOM after clicking `ブリーフ候補を作る`.
- [x] Default send behavior can still append a user message for normal chat usage — verify via source read of the default option.
- [x] Chat-mode assistant placeholder still receives streamed assistant tokens — verify in browser after brief suggestion or outline generation.
- [x] Action loading label clears on success or error — verify via source read and browser behavior after a request completes.

## Slice 2 — Workflow action wiring
- [x] `ブリーフ候補を作る` sends silently — verify via browser DOM: no visible `ブリーフ候補を作ってください`.
- [x] `ブリーフ候補を作る` shows `AI がブリーフ候補を作成中…` while running — verify via browser DOM during request.
- [x] `構成案を作る` sends silently — verify via browser DOM: no visible `記事の構成案を作ってください` and no duplicated raw notes as a user bubble.
- [x] `構成案を作る` shows `AI が構成案を作成中…` while running — verify via source read; browser response completed too quickly to capture the intermediate state.
- [x] `分析する` sends silently — verify via browser DOM or static source read.
- [x] `分析する` shows `AI が内容を分析中…` while running — verify via source read; browser response completed too quickly to capture the intermediate state.
- [x] Regenerate sends silently in draft mode — verify via static source read.
- [x] Regenerate uses `指示を反映して再生成中…` while running — verify via static source read.
- [x] Accepted proposal cards do not permanently show `記事を生成中…` — verify via source read.

## Slice 3 — Build and regression checks
- [x] Frontend image builds — verify via `docker compose build frontend`.
- [x] Frontend lint behavior is recorded — verify in Docker builder container.
- [x] No quality-number UI surface was added — verify via targeted `rg` scan.
