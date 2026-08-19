# Design — Global editorial fonts and English navigation

## Flows
- The user opens any route and sees the same structure and interactions with the new editorial serif
  typography.
- In the application shell, the user chooses `Workspace`, `Library`, or `Style Guide`; destinations,
  active indicator, settings, and logout behavior remain unchanged.
- In the workspace, typed or generated Markdown uses the same language-aware stack in edit, comparison,
  and preview states.

## Layout & states
- Apply the fonts at the root so default, loading, empty, error, disabled, modal, page, and slide states
  inherit them consistently.
- Use the ordered stack `Lora, Noto Serif JP, serif`. Lora supplies Latin glyphs; Japanese glyphs fall
  through to Noto Serif JP without per-string wrappers.
- Existing font utility names remain available but resolve to the new families, avoiding component-wide
  class churn.
- Replace the Markdown editor's explicit monospaced override with the editorial stack. Markdown preview
  code and preformatted content also use the editorial stack per the user's all-text requirement.
- Preserve layout geometry unless the new fonts cause a blocking overflow discovered during verification.

## Copy
- `ワークスペース` → `Workspace` in the top application navigation.
- `ライブラリ` → `Library` in the top application navigation.
- `スタイルガイド` → `Style Guide` in the top application navigation.
- All other copy remains unchanged.

## Decided by user
- Use the recommended global scope rather than limiting the typography change to navigation.
- Use Lora for all English/Latin text and Noto Serif JP for all Japanese text.
- Include generated articles in the global typography rule.
