# Design — OpenAI provider icon

## Flows
The flow is unchanged. Users see the provider/model indicator at the bottom of the workflow panel while using either guided writing workflow.

## Layout & states
- Default: the model button keeps its existing border, background, spacing, label, and position. The icon changes from a generic robot to the OpenAI brand icon.
- Loading/streaming: unchanged; the button remains disabled through the existing `disabled={isStreaming}` behavior.
- Empty: unchanged.
- Error: unchanged.

## Copy
- Existing text stays `OpenAI GPT-5.4 nano`.
- No new user-facing Japanese copy.

## Decided by user
- Use an OpenAI icon for the bottom provider/model button in this private thesis demo.
- Keep the usage restrained so it reads as provider identification, not app branding.
