# Testing — Global editorial fonts and English navigation

Phase 6 runs this file top to bottom. A result is recorded only after its stated method executes.

## Slice 1 — Root font loading
- [x] Lora and Noto Serif JP are loaded through `next/font/google`, expose the approved CSS variables,
  and do not change any manifest — verify by focused source inspection and manifest comparison.
- [x] The frontend production build and TypeScript succeed with both font loaders — verify with
  `docker compose build frontend`, never host `node_modules`.

## Slice 2 — Global and generated-content typography
- [x] The body, existing font utilities, Markdown editor, comparison text, preview prose, inline code,
  and code blocks resolve to the ordered Lora/Noto Serif JP stack — verify through focused source checks
  plus computed-style inspection in the rebuilt local application.
- [x] A mixed English/Japanese Markdown sample renders in both edit and preview modes without clipping
  or unusable overflow — verify in the authenticated local workspace after recreating the Docker
  frontend container.

## Slice 3 — English top navigation
- [x] The top navigation displays exactly `Workspace`, `Library`, and `Style Guide`; the previous three
  Japanese labels are absent from that navigation — verify through a local browser DOM snapshot.
- [x] All three links retain `/workspace`, `/library`, and `/style-guide`, English language semantics,
  and the current active indicator — verify through DOM attributes and navigation checks.
- [x] Representative `/`, `/workspace`, `/library`, `/style-guide`, `/research`, `/slide`, and `/login`
  surfaces remain readable with no blocking font-driven overflow — verify with local browser viewport
  inspection after the Docker rebuild.
