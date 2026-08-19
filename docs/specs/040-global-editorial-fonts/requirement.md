# Requirement — Global editorial fonts and English navigation

- **Status:** implemented
- **Spec:** 040-global-editorial-fonts

## Problem / why now
The application currently uses system sans-serif stacks and Japanese labels in the primary navigation.
The user wants the navigation labels in English and a consistent editorial serif system: Lora for all
Latin/English glyphs and Noto Serif JP for all Japanese glyphs, including generated articles in both
edit and preview modes.

## In scope
- Change the top application navigation labels to `Workspace`, `Library`, and `Style Guide`.
- Load Lora and Noto Serif JP through the existing Next.js `next/font/google` integration.
- Apply a global glyph-fallback stack with Lora first and Noto Serif JP second so mixed-language text
  selects the requested font per glyph.
- Remap the existing Latin, Japanese, and display font utilities to the requested fonts.
- Apply the requested stack to generated Markdown in the editor, preview, comparisons, inline code,
  and code blocks.
- Preserve Japanese copy outside the three top-navigation labels.

## Out of scope
- Translating page titles, home-page calls to action, footer links, workflow copy, or generated content.
- Changing routes, navigation behavior, icons, layout structure, colors, font sizes, or font weights.
- Adding a font package, local font files, a font picker, or a user preference.
- Backend, API, data, authentication, or article-generation changes.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** Root font loading lives in `frontend/app/layout.tsx`; the global font tokens and
  Markdown typography live in `frontend/app/globals.css`; navigation copy lives in
  `frontend/components/shell/Navbar.tsx`; English-language semantics live in `NavTab.tsx`; the
  explicit Markdown editor font override lives in `OutputEditor.tsx`. All routes inherit the new
  typography, so text metrics and wrapping may shift on the home, research, workspace, library,
  style-guide, login, and slide surfaces. States and interactions are unchanged. Success means Latin
  glyphs resolve through Lora and Japanese glyphs through Noto Serif JP across normal UI and generated
  Markdown.
- **Backend/API:** n/a. No endpoint, SSE, provider, agent-loop, business-rule, or quality-number impact.
- **Data/DB:** n/a. No persistence, crawler, source, or migration impact.
- **Cross-cutting:** No dependency or manifest change. `next/font` downloads Google Fonts at build time
  and self-hosts them in the frontend artifact. Lora's Latin subset is preloaded; Noto Serif JP is not
  preloaded so its larger Unicode-range resources load only when needed. No security, PII, secret, or
  observability change. Rollout is a normal frontend deployment; blast radius is global text layout.

## Acceptance criteria
1. The top navigation renders `Workspace`, `Library`, and `Style Guide` with the same destinations and
   active-state behavior as before.
2. Root layout self-hosts Lora and Noto Serif JP through `next/font/google` without a new dependency.
3. Global UI text uses the ordered Lora/Noto Serif JP stack, including mixed English/Japanese text.
4. Generated Markdown uses the requested stack in edit, comparison, and preview modes, including code.
5. The frontend production build succeeds in Docker and representative routes have no typography-driven
   overflow that blocks use or hides content.

## Delegated decisions
- Use glyph-level fallback rather than manually wrapping every English and Japanese substring.
- Keep all non-navigation copy in its existing language.
- Mark the three English navigation links with `lang="en"` for correct language semantics.
- Preserve current sizes, weights, spacing, and colors unless a build-breaking issue requires a
  mechanics-only adjustment.

## Open questions
None.
