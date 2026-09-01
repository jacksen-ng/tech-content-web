# Design — GPT-5.6 Luna migration

## Flows

- Existing model picker flow remains unchanged: open picker, choose OpenAI or Claude, close picker.
- When OpenAI is selected, the trigger and menu option identify the deployed model as
  `OpenAI GPT-5.6 Luna`.

## Layout & states

- Reuse the existing pill trigger and popover menu with no layout, spacing, color, icon, loading,
  disabled, or error-state changes.
- The existing width behavior remains content-driven and must continue to show the full model name
  without wrapping.

## Copy

- OpenAI option: `OpenAI GPT-5.6 Luna`
- Claude option: unchanged

## Decided by user

- Display GPT-5.6 Luna as the selected OpenAI model because the user explicitly selected that model.
