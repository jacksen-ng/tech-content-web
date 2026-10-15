# Design — GPT-6 Luna and Claude Sonnet 5.5 upgrade

## Flows

- Model picker flow unchanged: open picker, choose OpenAI or Claude, close picker.

## Layout & states

- Reuse the existing pill trigger and popover menu with no layout, spacing, color, icon, loading,
  disabled, or error-state change. Width stays content-driven; both labels must render on one line.

## Copy

- OpenAI option: `OpenAI GPT-6 Luna`
- Claude option: `Claude Sonnet 5.5`

## Decided by user

- The labels name the exact deployed models the user selected (`gpt-6-luna`, `claude-sonnet-5-5`).
