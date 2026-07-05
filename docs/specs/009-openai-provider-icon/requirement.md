# Requirement — OpenAI provider icon

- **Status:** implemented
- **Spec:** 009-openai-provider-icon

## Problem / why now
The workflow footer's OpenAI model button still uses a generic robot icon. The app now explicitly labels the OpenAI provider as `OpenAI GPT-5.4 nano`, and the thesis demo would be clearer if that provider indicator used a recognizable OpenAI brand icon in a restrained way.

## In scope
- Replace the workflow footer model button's generic `Bot` icon with an OpenAI icon from React Icons.
- Add `react-icons` as a frontend dependency after live npm provenance checks.
- Keep the existing button placement, label, colors, disabled state, and click behavior.
- Keep the icon small and inherited from current text color so it does not become product branding.

## Out of scope
- Do not add a full model selector or provider picker redesign.
- Do not change the OpenAI model string or backend provider behavior.
- Do not use OpenAI branding as the app's logo or primary brand identity.
- Do not touch deployment configuration.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** Placement is the existing bottom model button in `WorkflowPanel`. Component strategy is a minimal import swap: keep `lucide-react` for existing icons, add `BsOpenai` from `react-icons/bs` only for the OpenAI provider button. Visual state remains white `currentColor`, 13px, next to the existing `OpenAI GPT-5.4 nano` text. No copy, layout, loading, empty, or error changes.
- **Backend/API:** n/a. No API, agent-loop, prompt, provider abstraction, SSE, or quality-number surface change.
- **Data/DB:** n/a. No persistence, crawler, GCS layout, or locked data-source change.
- **Cross-cutting:** Adds one npm dependency, `react-icons@5.7.0`. Live registry provenance: package exists on npm, MIT license, official repository `react-icons/react-icons`, no direct runtime dependencies, `react` peer dependency only. Brand-risk mitigation: icon remains a small provider indicator in a private thesis demo and does not imply OpenAI endorsement.

## Acceptance criteria
1. `frontend/package.json` and `frontend/package-lock.json` include `react-icons@5.7.0`.
2. `WorkflowPanel` imports `BsOpenai` from `react-icons/bs` and no longer imports/uses `Bot` for the OpenAI model button.
3. The rendered model button still displays `OpenAI GPT-5.4 nano`.
4. The rendered model button contains an OpenAI icon SVG from React Icons.
5. The frontend Docker build passes.
6. A dependency audit or equivalent supply-chain check is run and recorded.

## Delegated decisions
- User approved proceeding with a React Icons OpenAI icon after being told a dependency approval was required.
- Use `BsOpenai` because React Icons exposes it, Bootstrap Icons categorizes it as a Brand icon, and it can inherit the current button color without custom styling.

## Open questions
None.
