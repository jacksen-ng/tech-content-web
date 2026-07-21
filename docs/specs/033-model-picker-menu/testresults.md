# Test results — model picker menu

Run at Phase 6. PASS/FAIL only after the stated method ran (L-006). Container-based per L-001/L-002.

| # | Criterion | Method | Status | Evidence |
|---|---|---|---|---|
| 1 | trigger opens a menu, no immediate switch | browser (live app) | **PENDING** (owner: user / `/run`) | logic verified by reading; app is live at :3000 |
| 2 | menu lists OpenAI + Claude, current checked | browser | **PENDING** (owner: user / `/run`) | `OPTIONS` = openai+claude; `Check` on `selected` |
| 3 | selecting switches provider + closes | browser | **PENDING** (owner: user / `/run`) | `select()` → `onProviderChange` + close |
| 4 | selecting active = no-op, still closes | browser | **PENDING** (owner: user / `/run`) | `if (value !== provider)` guard |
| 5 | outside-click + Escape close | browser | **PENDING** (owner: user / `/run`) | `mousedown`/`keydown` listeners while open |
| 6 | disabled while streaming | browser | **PENDING** (owner: user / `/run`) | `disabled={isStreaming}` blocks open |
| 7 | keyboard focus visible on trigger + options | browser | **PENDING** (owner: user / `/run`) | `focus-visible:ring-*` on trigger + options |
| 8 | `npm run build` + lint pass in container | `docker compose up -d --build frontend` | **PASS** | `RESULT: FE_REBUILD_OK`; `✓ Compiled successfully in 4.9s` (tsc + lint clean after removing the old toggle + its imports); container recreated, `/workspace` → 200 |
| 9 | L-005 new file tracked | `git status --short` | **PASS** | lists `ModelSelector.tsx` + `docs/specs/033-*` |
| 10 | L-010 punctuation | codepoint grep | **PASS** | no half-width `()`/`:` adjacent to JP (only reused `モデル` + latin model names) |

## Phase 7 gate + re-verify (after code-review fixes)
- `/code-review` (workflow, effort low→ran at high, 12 agents): 4 findings, 0 refuted.
  - #1 untracked `ModelSelector.tsx` would break CI build-from-checkout if committed without staging —
    handled at commit (stage the new file); bumped L-005 (hits→2, promotion proposed).
  - #2 (CONFIRMED) menu options not gated by `disabled` → could switch mid-stream — **fixed**: auto-close
    menu on `disabled` + early-return guard in `select`. Lesson L-012.
  - #3 (CONFIRMED) `role="menu"`/`menuitemradio` promised a keyboard model not implemented — **fixed**:
    downgraded to a disclosure (`aria-haspopup="true"`/`aria-expanded`, `aria-pressed` options,
    focus-into-menu on open, Escape). Lesson L-013.
  - #4 (PLAUSIBLE, latent) fallback would mislabel `gemini`/`auto` as OpenAI — **residual, out of scope**:
    the picker deliberately lists only openai/claude, `page.tsx` initializes/only sets those two, so the
    state is unreachable in current wiring. Recorded as residual risk; revisit if gemini/auto ever become
    selectable.
- Re-verify after fixes (container): **PASS** — `RESULT: FE_REBUILD_OK` + `✓ Compiled successfully in
  6.5s`; container recreated; `/workspace` → 200.

## Summary
- Verified now (container / static): frontend build + tsc + lint (twice, incl. post-fix), L-005, L-010,
  and the code-review gate with the two CONFIRMED findings fixed + re-verified. Live app updated.
- PENDING (needs the running app / browser): the interactive behaviours (open, select, close on
  outside/Escape, disabled while streaming, keyboard focus). App is live at http://localhost:3000/workspace;
  owner: user, or a follow-up `/run`.
