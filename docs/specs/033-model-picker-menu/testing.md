# Testing — model picker menu

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.
Frontend build/lint + app runs happen in containers (L-001/L-002). Results → testresults.md as PENDING
until the method runs (L-006).

## Slice 1 — Model picker popover
- [ ] Clicking the モデル trigger opens a menu and does NOT immediately switch models — `/run` the
  frontend in docker, open `/workspace`, click the trigger, observe.
- [ ] The menu lists exactly two options — OpenAI (`OpenAI GPT-5.4 nano`) + Claude (`Claude Sonnet 5`)
  — each with brand icon; the current provider shows a check — observe.
- [ ] Selecting the non-active model switches the active provider (trigger label/icon updates) and
  closes the menu — observe; optionally confirm the next request sends the chosen `provider`.
- [ ] Selecting the already-active model closes the menu with no change — observe.
- [ ] Outside-click and Escape both close the menu — observe.
- [ ] While a draft is generating (streaming), the trigger is disabled and the menu will not open —
  start a generation and try.
- [ ] Keyboard: trigger and options are focusable with a visible focus ring — tab through, observe.
- [ ] `npm run lint` + `npm run build` pass in the container (L-001) — run in the frontend container.
- [ ] L-005: `git status` lists the new `ModelSelector.tsx` and `docs/specs/033-*` before shippable —
  `git status --short`.
- [ ] L-010: any new JP copy is full-width-consistent (here only the reused `モデル` label + latin model
  names) — codepoint grep on the new file.
