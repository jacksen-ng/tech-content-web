# Design — model picker menu

UI/UX work. Japanese copy (full-width punctuation per L-010); no emoji — lucide-react for chevron/check,
existing brand icons (`BsOpenai`/`SiClaude`) kept. Reuses workspace tokens (`border-app-line`,
`bg-white`, `shadow-card`, `text-ink-text`/`text-ink-muted`, `accent`, `pressable`).

## Flows
1. Default: the モデル row shows a trigger with the current model's brand icon + label + a `ChevronDown`.
2. Click trigger → a popover menu opens directly above/below the trigger listing the models.
3. Click a model row → `onProviderChange(value)` fires, the menu closes, the trigger updates to the
   chosen model.
4. Click outside the menu or press Escape → menu closes with no change.
5. While `disabled` (streaming): trigger is dimmed and non-interactive; menu cannot open.

## Layout & states
- **Trigger** (replaces today's toggle button): same pill placement in the モデル row, right-aligned.
  `pressable inline-flex items-center gap-1.5 rounded-full border border-app-line bg-white px-3 py-1.5
  text-[11px] text-ink-text shadow-sm`, with brand icon + `MODEL_LABELS[provider]` + a small
  `ChevronDown` (size 12, `text-ink-muted`, rotates 180° when open). `aria-haspopup="menu"`,
  `aria-expanded`. Disabled → `opacity-50 cursor-not-allowed`.
- **Menu** (popover): absolutely positioned, anchored to the trigger, `min-w-[200px]`, `rounded-xl
  border border-app-line bg-white shadow-card p-1`, `role="menu"`. Opens above the row (the モデル row
  sits at the panel bottom) — position with `bottom-full mb-2 right-0`.
- **Option row**: `role="menuitemradio"` `aria-checked`, full-width `flex items-center gap-2 rounded-lg
  px-2.5 py-2 text-xs text-ink-text hover:bg-ink-surface`; brand icon + label on the left, a lucide
  `Check` (size 14, `text-accent`) on the right for the active one. Selected row also gets
  `bg-accent-soft/60`.
- **Empty / error:** none — the option list is static (two entries).
- **Focus:** trigger and each option are buttons with visible `focus-visible` ring
  (`focus-visible:ring-2 focus-visible:ring-accent/30`). Escape returns focus to the trigger.

## Copy
- Row label: `モデル` (unchanged).
- Options (reuse `MODEL_LABELS`): `OpenAI GPT-5.4 nano`, `Claude Sonnet 5`.
- No helper text needed; the menu is self-evident. No emoji.

## Decided by user
- Popover menu anchored under the モデル row; opens on click, switches only on selection.
- Two options (OpenAI, Claude); current marked with a check.
- Disabled while streaming (parity with current behaviour).
