# Requirement — frontend UX polish (workspace)

- **Status:** approved <!-- draft | approved | implemented | superseded -->
- **Spec:** 002-frontend-ux-polish

## Problem / why now
The workspace UI/UX feels weak across all four surfaces the user named: visual style, information
hierarchy / readability, the conversation → generation flow, and the first-screen / onboarding
impression. The v1 north star is "the advisor opens the URL and gets it within 30 seconds"; first
impression decides a lot. We want comprehensive visual + interaction polish **within the locked
two-column architecture** — no structural rewrite.

## In scope (all four pain areas — user-confirmed)
- **Visual:** a refined neutral palette + ONE restrained accent (used sparingly), a consistent
  spacing/padding rhythm, a refined type scale (retire the cramped 10–11px micro-labels), subtle
  depth (border/shadow/radius tokens), real hover/focus states.
- **Hierarchy / readability:** a stronger left-column header / value proposition; de-emphasize the
  single-option provider selector; clearer, less cryptic section labels.
- **Conversation → generation flow:** fix the **stale 「生成」 empty-state copy** (the button was
  removed — drift); refine message bubbles + role distinction; refine the propose card and the
  streaming affordance; add example-topic quick-starts in the empty state to hit the 30s goal.
- **First-screen / onboarding:** tighten onboarding copy + hierarchy (keep the < 1-minute feel);
  polish the navbar; improve the workspace empty state.

## Out of scope
- Structural changes to the locked layout/flow: two-column split, single 「送信」 button, propose →
  draft confirmation, OnboardingModal-on-first-visit — **preserved**.
- Dark mode, mobile layout, multi-language UI — locked out of v1.
- New SSE events / backend contract changes / new runtime dependencies.
- New nav features (export / publish / history).
- Adding a real second provider option (selector stays GPT-only; just de-emphasized visually).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** `app/globals.css` design tokens; components under `intent/`, `output/`,
  `onboarding/`, `shell/`. **Reuse existing components — restyle, do not restructure.** Icons stay
  lucide-react; copy stays Japanese. States revisited per component (default / streaming / empty /
  error). State management unchanged (`useChatStream` / `useStageMachine` / `useUserProfile` untouched).
  Ripple: every workspace component is touched cosmetically — primary risk is visual regression, not logic.
- **Backend/API:** n/a — no contract change.
- **Data/DB:** n/a.
- **Cross-cutting:** no new deps (`motion` + `lucide-react` already present; Tailwind v4 theme tokens);
  in-vertical; no secrets; rollout via `deploy-frontend.yml` (touches `frontend/**`); blast radius =
  the workspace's whole appearance, revertible by reverting the commit.

## Acceptance criteria
1. The stale 「生成」 copy is gone everywhere — no reference to a button that no longer exists.
2. A defined token set (palette incl. one accent, spacing, type scale, radius) is applied consistently;
   left vs right column horizontal padding rhythm is consistent.
3. The empty state offers ≥ 3 Japanese example-topic quick-starts that prefill (and/or submit) the textarea.
4. The provider selector is de-emphasized — no longer a full-width labeled section for a single option.
5. All four pain areas are visibly improved; locked architecture + UX decisions intact; no emoji; copy Japanese.
6. `next build` + `eslint` pass; two-column layout, single 送信, propose → draft, and onboarding all still function.

## Delegated decisions
- **Redesign scope** = polish within the locked two-column architecture (recommendation taken; user-confirmed).
- **Pain areas** = all four (visual, hierarchy, flow, onboarding) — user-selected.

## Open questions
(none blocking — the specific accent hue is proposed in `design.md §Tokens` and confirmed at the Phase-2 gate)
