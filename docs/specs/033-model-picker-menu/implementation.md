# Implementation — model picker menu

- **Proposed branch:** `feat/033-model-picker-menu` <!-- creating it is a git action, approved per-action at Phase 8 -->

## Slices

### Slice 1 — Frontend: replace the toggle with a popover model picker
Touched surfaces → **tcw-frontend**.
- `frontend/components/workflow/ModelSelector.tsx` — NEW client component. Props:
  `{ provider: LlmProvider; onProviderChange: (p: LlmProvider) => void; disabled?: boolean }`.
  - `OPTIONS: { value: LlmProvider; label: string; icon }[]` = `[openai, claude]` (labels from a local
    map or the moved `MODEL_LABELS`; icons `BsOpenai`/`SiClaude`).
  - Local `open` state; a `ref` on the wrapper + a `mousedown`/`click` document listener to close on
    outside-click; a `keydown` listener for Escape (returns focus to the trigger).
  - Trigger `<button aria-haspopup="menu" aria-expanded={open}>` with icon + `MODEL_LABELS[provider]` +
    `ChevronDown` (rotates when open); `disabled` blocks opening.
  - Menu `role="menu"` with `role="menuitemradio" aria-checked` option buttons; selecting calls
    `onProviderChange(value)` then closes. No-op when value === provider (still closes).
  - `prefers-reduced-motion`-safe (no essential animation; a short fade/scale is optional and gated).
- `frontend/components/workflow/WorkflowPanel.tsx` — replace the モデル-row `<button>` block
  (the `onClick={() => onProviderChange(provider === 'claude' ? 'openai' : 'claude')}` button, ~lines
  192–200) with `<ModelSelector provider={provider} onProviderChange={onProviderChange}
  disabled={isStreaming} />`. Keep the row wrapper + `モデル` label. Move or export `MODEL_LABELS` so
  both use one source (import from ModelSelector, or keep in WorkflowPanel and pass down — prefer
  co-locating the label map with the selector).
- No change to `page.tsx` (owns `provider` + `setProvider`), the SSE layer, or the backend.

## Authorized Tier-2 actions
- Add `ModelSelector.tsx`; edit `WorkflowPanel.tsx`.
- Run frontend build + lint **inside the container** (L-001), recreate to observe (L-002).
- NOT authorized here (dead rules — per-action approval at Phase 8): branch creation, any commit/push,
  any delete.

## Deviation log
- **Trigger style kept as the existing dark pill** (`border-ink-text bg-ink-text text-white`) rather
  than design.md's lighter `bg-white border-app-line` — the user asked to change the *interaction*
  (click → pick), not the appearance, so keeping the resting look identical (only adding a white
  `ChevronDown`) is the least-surprising change. The popover menu itself is the white card from
  design.md. Mechanics-only; approved intent (explicit picker) unchanged.
- `MODEL_LABELS` (previously a `Record<LlmProvider,string>` with all 4 providers) was not moved
  wholesale; the two chat options + their labels/icons now live co-located in `ModelSelector.OPTIONS`,
  and the unused `gemini`/`auto`/`自動` labels were dropped with it (they were only ever read by the
  removed toggle). No other code referenced `MODEL_LABELS`.
