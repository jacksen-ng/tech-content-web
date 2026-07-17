# Design — Transparent app navbar

Only when the work touches UI/UX. User-facing copy stays Japanese; no emoji (lucide-react for icons).

## Flows

Unchanged — no interaction changes; surface treatment only.

## Layout & states

- `.app-navbar`: `background: transparent`; `backdrop-filter` removed; `border-bottom`
  removed. Height stays 64px; padding, z-index, flex layout untouched.
- Rationale (subtractive polish): content panels below carry their own card boundaries,
  so the bar needs no separator of its own; the shell gradient shows through and the
  nav reads as floating labels, matching the lighter homepage feel.
- States: default / active tab / hover / disabled — all inherited unchanged from
  `NavTab` and `Button`; verified for legibility against the gradient.

## Copy

Unchanged (ワークスペース / ライブラリ / スタイルガイド / 設定).

## Decided by user

- Fully transparent with the bottom hairline removed (over "keep hairline" and
  "lighter glass"), 2026-07-17.
