# Test results — Global editorial fonts and English navigation

- **Spec:** 040-global-editorial-fonts
- **Date:** 2026-08-19

## Slice 1 — Root font loading

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Both requested fonts use `next/font/google` with approved variables and no manifest change | Focused source checks plus `sha256sum` before and after implementation | **PASS** | `Lora` and `Noto_Serif_JP` expose `--font-lora` and `--font-noto-serif-jp`; package and lockfile hashes remained `88fc5a…5af6` and `28711d…f27`. |
| Production build and TypeScript succeed | `docker compose build frontend` | **PASS** | Next.js 16.1.3 compiled successfully, TypeScript completed, static generation reached 10/10, and the route table included every expected app route. |

## Slice 2 — Global and generated-content typography

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Global UI, utilities, editor, comparison, preview, inline code, and code blocks use the ordered requested stack | Focused source checks and computed-style inspection in the rebuilt local Chrome session | **PASS** | Body, Japanese heading, editor, Markdown container, inline code, and preformatted code all computed to `Lora, Lora Fallback, Noto Serif JP, Noto Serif JP Fallback, serif`; comparison text inherits the remapped `font-sans-jp` utility. |
| Both families are present as self-hosted font faces | Browser CSSOM and observed page-asset inventory | **PASS** | CSSOM contained 8 Lora and 125 Noto Serif JP `@font-face` rules; Noto rules included Unicode ranges, and the rendered workspace observed 14 local font assets. |
| Mixed English/Japanese Markdown is usable in edit and preview modes | Filled a local editor with a mixed heading, prose, inline code, and code block; inspected both tabs | **PASS** | Both modes retained the approved font stack; editor and preview had no horizontal clipping or overflow. |

## Slice 3 — English top navigation

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Navigation copy is exactly the approved English set | Local browser DOM snapshot | **PASS** | The navigation rendered `Workspace`, `Library`, and `Style Guide`; the previous Japanese labels were absent from the top navigation. |
| Routes, language semantics, and active indicator remain correct | Navigated to all three destinations and inspected DOM attributes/classes | **PASS** | Each link retained its approved href and `lang="en"`; exactly the current route owned `is-active` and `.app-nav-indicator`. |
| Representative routes remain readable without blocking typography overflow | Browser viewport inspection on `/`, `/workspace`, `/library`, `/style-guide`, `/research`, `/slide`, and `/login` | **PASS** | Every route inherited the approved stack and reported no document/body horizontal overflow. |

## Quality and security gates

- Focused container lint for `layout.tsx`, `Navbar.tsx`, and `NavTab.tsx`: **PASS**.
- Full container lint: **PRE-EXISTING FAILURE** with 8 errors and 2 warnings. The findings are existing
  hook/effect and placeholder-component issues; `OutputEditor.tsx` has two existing effect findings at
  lines 50 and 61, while the spec 040 change is the font class at line 175.
- `/code-review`: **UNAVAILABLE** in the current tool surface. Focused inspection found no route,
  state, event, data, or dependency change outside the approved font and copy scope.
- `/security-review`: **UNAVAILABLE** in the current tool surface. The change adds no input handling,
  external runtime request, data flow, auth behavior, secret, or executable content.

## Pre-existing hard-rule finding

The representative route audit found that `/slide` currently contains 12 slides and uses the title
`AIコーディング領域における技術記事のエンゲージメント要因分析と執筆支援システム`.
This conflicts with the settled repository constraint requiring exactly 8 slides and the exact title
`AIコーディング記事のコミュニティ反応分析と執筆支援`. Spec 040 did not modify slide content or
count; correcting this requires a separate approved task.

## Self-correction note

The first implementation mapped `font-sans-latin` to Lora without the Japanese fallback. A final
usage audit found that an existing component can render the Japanese fallback string `完了` inside
that utility. The token was corrected to the full Lora/Noto Serif JP stack, the Docker production
build was rerun successfully, the frontend container was recreated, and the utility's computed style
was reverified in the browser.
