# Design — OpenAI GPT-5.4 nano model

## Flows
The workflow panel remains unchanged. Users see the model pill in the existing footer area of the left workflow column while using either the new-content or improve-existing flow.

## Layout & states
- Default: the current OpenAI provider button keeps its icon, shape, spacing, disabled behavior, and placement.
- Loading: unchanged; streaming still disables the provider button.
- Empty: unchanged.
- Error: unchanged; provider errors continue to render through the existing chat/error path.

## Copy
- Existing label: `OpenAI GPT-4o`
- New label: `OpenAI GPT-5.4 nano`
- Language: model branding text only; no new Japanese UI copy.

## Decided by user
- The requested target model family is GPT-5.4 nano; the official API model id is `gpt-5.4-nano`.
