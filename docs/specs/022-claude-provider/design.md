# Design — Claude Sonnet 5 as a selectable content-generation model

Only when the work touches UI/UX. User-facing copy stays Japanese; no emoji (lucide-react for icons).

## Flows

- Workspace entry → IntentColumn model selector now offers two options (GPT / Claude)
  → the chosen `LlmProvider` value rides every chat request exactly as today
  (`provider` field) → all downstream workflow actions (brief suggestion, outline,
  generation, regeneration) use the selected provider. No new flow states.
- WorkflowPanel (bottom "モデル" control): currently a single button hard-wired to
  `onProviderChange('openai')`. Becomes a **click-to-flip pill** (decided by user):
  one click flips the active provider `openai → claude → openai`, the pill's icon and
  label swap in place (`(OpenAI icon) OpenAI GPT-5.4 nano` ⇄ `(Claude icon) Claude
  Sonnet 5`). No menu, no extra affordance — with exactly two options the flip is the
  lowest-friction interaction; upgrade path to a popover menu is deferred until a
  third model exists. Disabled while streaming (existing behavior preserved).

## Layout & states

- **IntentColumn** — `PROVIDER_OPTIONS` gains `{ value: 'claude', label: 'Claude' }`;
  rendering/markup of the segmented options unchanged.
- **WorkflowPanel** — `MODEL_LABELS` gains `claude: 'Claude Sonnet 5'`; button icon
  switches by provider: `BsOpenai` (existing) for openai, the Claude/Anthropic glyph
  from the already-installed `react-icons` package for claude (brand icon identifies
  the provider directly, stays visually subordinate — consistent with the existing
  OpenAI glyph; if the installed `react-icons` version lacks a Claude glyph, fall back
  to lucide `Sparkles`-class generic, no new dependency).
- States: default / streaming-disabled as today. No new loading/empty/error states —
  provider errors surface through the existing SSE error path.

## Copy

- Selector labels: `GPT` / `Claude` (product names stay latin, matching existing
  convention).
- Model label: `Claude Sonnet 5` alongside existing `OpenAI GPT-5.4 nano`.
- `モデル` caption and all action-state copy (`記事を生成中…` etc.) unchanged.

## Decided by user

- Add Claude (Sonnet 5) as a UI-selectable generation model — this request.
- WorkflowPanel switcher = click-to-flip pill (chosen over popover menu, 2026-07-17).
- Everything else UI-side is mechanical extension of the existing selector; delegated
  decisions recorded in requirement.md.
