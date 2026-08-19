# Requirement — Workspace selector copy cleanup

- **Status:** implemented
- **Spec:** 039-workspace-selector-copy-cleanup

## Problem / why now
The workspace entry state currently repeats low-priority helper copy above and inside the two workflow
cards. The user wants a more subtractive selector that keeps only the main question and the two action
names. This spec supersedes only the helper-copy requirement in spec 013; its remaining visual-system
decisions stay unchanged.

## In scope
- Remove the `WRITING WORKSPACE` eyebrow above `どのように始めますか？`.
- Remove the sentence `今ある素材に合わせて、記事づくりの入口を選んでください。`.
- Remove the explanatory sentence under `既存の記事を改善`.
- Remove the explanatory sentence under `新しく記事を作る`.
- Let the affected layout compact naturally without adding replacement copy or decorative spacing.

## Out of scope
- Changing the main heading, workflow action names, icons, arrows, colors, card order, or click behavior.
- Changing active-workflow screens, the editor, provider selector, backend, APIs, or data.
- Removing other compact labels outside the initial workflow selector.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** The change is limited to the initial `WorkflowSelector` rendered by
  `frontend/components/workflow/WorkflowPanel.tsx`. Reuse the existing component and tokens; remove
  four static text elements and the now-unneeded top margin on the main heading. Default content is
  simplified; loading, error, empty, disabled, and persisted state are unchanged. Success means the
  four helper strings are absent while both workflow actions remain usable.
- **Backend/API:** n/a. No API, SSE, agent-loop, provider, business-rule, or quality-number impact.
- **Data/DB:** n/a. No persistence, crawler, source, or migration impact.
- **Cross-cutting:** No dependency, auth, security, PII, observability, or domain-scope change. Rollout
  is a normal frontend deployment. Blast radius is limited to hierarchy and spacing in the workspace
  entry selector.

## Acceptance criteria
1. The initial selector does not render `WRITING WORKSPACE` or the helper sentence below the main heading.
2. Neither workflow card renders its explanatory sentence.
3. `どのように始めますか？`, `既存の記事を改善`, and `新しく記事を作る` remain visible.
4. Both workflow cards retain their existing selection behavior and the frontend builds successfully.

## Delegated decisions
None. The requested removal and non-replacement of the four helper texts are explicit.

## Open questions
None.
