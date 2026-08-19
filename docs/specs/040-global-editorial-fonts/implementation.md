# Implementation — Global editorial fonts and English navigation

- **Proposed branch:** `codex/040-global-editorial-fonts` — proposal only; creating or switching
  branches requires separate explicit approval.

## Slices
1. Load Lora and Noto Serif JP in the root layout and expose their CSS variables → `layout.tsx` →
   `tcw-frontend`.
2. Rewire global and utility font stacks, including Markdown content and the editor override →
   `globals.css`, `OutputEditor.tsx` → `tcw-frontend`.
3. Replace the three top-navigation labels and mark them as English → `Navbar.tsx`, `NavTab.tsx` →
   `tcw-frontend`.

## Grounding
- Next.js 16.1.3's local type declarations expose variable `Lora` and `Noto_Serif_JP` loaders from
  `next/font/google`.
- Official Next.js font guidance confirms CSS-variable integration, build-time download, and self-hosted
  delivery without runtime Google requests.
- No package or lockfile change is required.

## Authorized Tier-2 actions
After this spec set is approved: edit the five listed frontend files, run `testing.md`, create
`testresults.md`, and update these spec documents. No git action, delete, dependency change, deploy,
or unrelated typography refactor is authorized.

## Deviation log
None.
