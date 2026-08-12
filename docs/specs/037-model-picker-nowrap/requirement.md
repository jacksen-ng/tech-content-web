# Requirement — model picker single-line labels

- **Status:** implemented
- **Spec:** 037-model-picker-nowrap

## Problem / why now
The workspace model picker wraps `OpenAI GPT-5.4 nano` onto two lines only when OpenAI is selected.
The current menu has a `200px` minimum width, the selected row adds a trailing check icon, and the
label is allowed to wrap. This makes the same option change height and alignment depending on which
provider is active.

## In scope
- Keep both model labels on one line in every selection state.
- Size the menu from its longest option while retaining a sensible minimum width.
- Reserve a stable trailing check column for every option so selection does not alter label space.
- Preserve the current icons, colors, model names, trigger appearance, and picker behavior.

## Out of scope
- Renaming, shortening, adding, or removing models.
- Redesigning the model row, trigger pill, or picker interaction.
- Backend, provider, API, SSE, or persistence changes.
- New dependencies.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** Update only `frontend/components/workflow/ModelSelector.tsx`. The popover remains
  anchored above and right-aligned to the existing trigger. Its width follows the longest option;
  labels use no-wrap text; both rows reserve equal icon, label, and check columns. Default, selected,
  hover, focus, disabled, outside-click, and Escape behavior remain unchanged. Success is visible when
  OpenAI and Claude both remain single-line and aligned before and after switching providers.
- **Backend/API:** n/a. No request shape, provider state, SSE event, agent loop, grounding rule, or
  quality-number surface changes.
- **Data/DB:** n/a. No relational state, R2 object, Upstash session, crawler source, or cadence change.
- **Cross-cutting:** Frontend-only CSS/class adjustment with no package change, secrets, PII, logging,
  or rollout mechanism. The task remains inside the AI-coding writing workspace. Blast radius is the
  workspace model popover; a regression could cause overflow or misaligned rows but cannot select an
  invalid provider.

## Acceptance criteria
1. `OpenAI GPT-5.4 nano` and `Claude Sonnet 5` each render on exactly one line whether selected or not.
2. The option icon, label, and trailing check position stay aligned when switching providers.
3. The menu remains right-anchored above the trigger and expands only enough for its longest option.
4. Open, select, outside-click, Escape, focus, and disabled-while-streaming behavior remain unchanged.
5. No model copy, backend/API behavior, dependency manifest, or unrelated UI changes.

## Delegated decisions
- Use content-driven menu sizing, no-wrap labels, and a permanently reserved check column instead of a
  fixed-width or full-row menu. The user accepted the recommended option on 2026-08-12.

## Open questions
None.
