# Requirement — model picker menu

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 033-model-picker-menu

## Problem / why now
The workspace model selector (`WorkflowPanel.tsx` モデル row) is a single button that toggles
`openai ⇄ claude` on every click — the user can't see or choose which model they're switching to; one
click just flips to "the other one". The user wants an explicit picker: click opens a menu that lists
the selectable models, and the user chooses which one to switch to.

## In scope
- Replace the toggle button with a click-to-open menu (popover) anchored to the モデル row.
- The menu lists the chat models with icon + label, marks the currently-selected one, and switches the
  provider only when the user picks one; picking closes the menu.
- Close on outside-click and Escape; keyboard-focusable trigger and options.
- Keep the existing "disabled while streaming" behaviour.
- Japanese copy; no emoji (lucide-react for the chevron/check; existing brand icons kept).

## Out of scope
- Adding `gemini` or `auto` to the chat picker — `gemini` is offline-only (narrator/crawler), not a
  chat provider, and `auto` is not wired into this UI; surfacing either would be a broken/mislabeled
  option. (Flag for a separate decision if ever wanted.)
- Any backend / provider-abstraction / API change — `page.tsx` already owns `provider` state and
  `onProviderChange`; this only changes how the value is chosen.
- The unused `IntentColumn` provider selector (dead code, not rendered in the workspace).
- New dependencies.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** New `components/workflow/ModelSelector.tsx` (popover menu). `WorkflowPanel.tsx`
  swaps its inline toggle `<button>` (the モデル row, ~lines 189–202) for `<ModelSelector provider=…
  onProviderChange=… disabled={isStreaming} />`. `MODEL_LABELS` + brand icons (`BsOpenai`/`SiClaude`)
  are reused. Provider state, `onProviderChange`, and the `ChatRequest.provider` wire field are
  unchanged.
- **Backend/API:** n/a. No route, agent, schema, or provider change. Quality-number red line unaffected.
- **Data/DB:** n/a.
- **Cross-cutting:** No new package (lucide-react `Check`/`ChevronDown` already available). Frontend-only
  blast radius, confined to the workspace left panel's model row.

## Acceptance criteria
1. Clicking the モデル trigger opens a menu; it does not immediately switch the model.
2. The menu lists exactly the two chat models — OpenAI (`OpenAI GPT-5.4 nano`) and Claude
   (`Claude Sonnet 5`) — each with its brand icon and label, and a check marks the current selection.
3. Selecting a model sets it as the active provider and closes the menu; selecting the already-active
   one is a no-op (still closes).
4. The menu closes on outside-click and on Escape.
5. While streaming, the trigger is disabled and the menu cannot be opened (parity with current).
6. Copy stays Japanese; no emoji; keyboard focus is visible on trigger and options.

## Delegated decisions
- Model list = the two working chat providers only (OpenAI, Claude); `gemini`/`auto` excluded — reason
  above. (Recommended; user can reopen.)
- Interaction pattern = a popover menu anchored under the モデル row (not a full modal / not a segmented
  always-open control). (Recommended.)

## Open questions
None.
