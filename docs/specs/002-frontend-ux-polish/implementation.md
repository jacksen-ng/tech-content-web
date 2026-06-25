# Implementation — frontend UX polish (workspace)

- **Proposed branch:** `feat/frontend-ux-polish` (creating it is a git action, approved per-action at Phase 8)

Slices are ordered smallest-shippable-first so each is independently reviewable in the running app.
All slices: **tcw-frontend**. Reuse components — restyle, never restructure.

## Slices
1. **Design tokens + copy-drift fix** → `frontend/app/globals.css`, `frontend/components/intent/IntentColumn.tsx`
   - Land the token set (palette + accent + spacing + type + radius + shadow) in `globals.css` `@theme`.
   - Fix the stale 「生成」 empty-state copy. Smallest, highest-confidence, immediately visible win.
2. **Left column: header, selector, quick-starts** → `frontend/components/intent/{IntentColumn,IntentTextarea}.tsx`
   (+ a small `QuickStartChips` if a new component is cleaner than inlining)
   - New value-prop header; demote provider selector to a compact inline control; add ≥ 3 quick-start
     chips that prefill the textarea; refined textarea border / focus ring / 送信 button.
3. **Conversation + propose card** → `frontend/components/intent/{ConversationList,PromptProposalCard}.tsx`,
   `frontend/components/output/MessageSources.tsx`
   - Bubble spacing / role affordance / radius; raise + accent the pending propose card; restyle
     provider_switch caption and source pills.
4. **Output editor** → `frontend/components/output/{OutputEditor,OutputColumn,SourcesList}.tsx`
   - Align padding rhythm; refined tabs + active indicator; accent streaming pulse; refined empty/preview states.
5. **Navbar + onboarding** → `frontend/components/shell/{Navbar,NavTab}.tsx`,
   `frontend/components/onboarding/OnboardingModal.tsx`, `frontend/components/ui/Button.tsx`
   - Active-tab accent indicator; settings hover; tighten modal spacing/labels; unify button styles via `ui/Button`.

## Authorized Tier-2 actions
- Edit/create the frontend files listed above (restyle + the new `QuickStartChips` if used).
- Update this spec's `testing.md` checkboxes and write `testresults.md` during Phase 6.
- No git actions, no deletes, no dependency installs (those are per-action / privileged).

## Deviation log
- 2026-06-22: quick-start prefill implemented via **key-remount** of `IntentTextarea` (parent bumps a
  `key`, child re-inits `useState(initialValue)`) instead of a `useEffect`+`setState`. Avoids the
  `react-hooks/set-state-in-effect` lint rule and is more idiomatic. Same approved behavior.
- 2026-06-22: also retired `text-[10px]/[11px]` in `components/library/PostCard.tsx` (Library surface,
  not in the workspace scope). Minor adjacent type-scale consistency fix tied to the "retire micro-labels"
  decision; 2 className-only lines, no logic. Noted rather than silently expanding scope.
- 2026-06-22: Phase-6 verification initially run on the HOST, then corrected to run inside the
  container (docker compose build + builder-stage lint) per the tooling-in-Docker rule.
