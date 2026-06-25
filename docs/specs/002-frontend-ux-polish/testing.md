# Testing — frontend UX polish (workspace)

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.
App-behavior criteria use `/run` (workspace at localhost:3000) + visual inspection.

## Slice 1 — tokens + copy-drift fix
- [ ] No 「生成」-button reference remains — verify via `grep -rn "「生成」" frontend/components` returns
      only legitimate uses (none in empty-state copy).
- [ ] Tokens defined in `globals.css` and referenced (no stray `text-[10px]`/`text-[11px]`) — verify via
      `grep -rn "text-\[1[01]px\]" frontend` is empty + read `globals.css`.

## Slice 2 — left column
- [ ] Empty state shows ≥ 3 quick-start chips; clicking one prefills the textarea — verify via `/run` + click.
- [ ] Provider selector is a compact inline control, not a full-width labeled section — verify via `/run` visual.
- [ ] 送信 still sends; textarea disabled while streaming — verify via `/run` send a message.

## Slice 3 — conversation + propose
- [ ] Propose chip still appears on convergence; はい streams the article into the right editor — verify via `/run`.
- [ ] accepted / declined / pending states render correctly — verify via `/run` accept then a fresh decline.

## Slice 4 — output editor
- [ ] 編集 / プレビュー tabs switch; left+right horizontal padding visually aligned — verify via `/run` visual.
- [ ] Streaming forces preview + shows the pulse indicator — verify via `/run` during a draft.

## Slice 5 — navbar + onboarding
- [ ] Active nav tab shows the accent indicator; settings cog reopens onboarding — verify via `/run` click.
- [ ] OnboardingModal opens on first visit (fresh `localStorage`), skip + save both work — verify via `/run` incognito.

## Whole-feature gates
- [x] `next build` passes **in container** — `docker compose build frontend` (node:22-alpine). PASS.
- [~] `npm run lint` — run **in container** (builder stage). 7 problems remain, **all pre-existing**;
      this change introduces 0 new lint errors (see testresults.md). Pre-existing `set-state-in-effect`
      debt is out of scope and flagged to the user.
- [x] No emoji anywhere; all new copy Japanese — `grep` + manual read. PASS (lucide `Sparkles` icon).
