# 001 — Motion foundation, modal entrances, press feedback, propose-card entrance

- **Status**: DONE (implemented 2026-07-14; containerized build green, styles verified in running app)
- **Commit**: 55c83f5
- **Severity**: HIGH
- **Category**: Cohesion & tokens / Physicality & origin / Purpose & frequency (feedback)
- **Estimated scope**: 6 files (1 CSS, 5 TSX), ~90 changed lines, no structural changes

Merges audit findings #1 (no motion tokens, no reduced-motion), #2 (modals teleport), #3 (no press feedback), #4 (propose card appears abruptly). They share one fix pattern: a token + utility-class foundation in `globals.css`, then class additions in components.

Product personality: a crisp professional writing tool. All motion must be fast, restrained, `ease-out`, zero bounce.

## Problem

**1. No motion foundation.** `frontend/app/globals.css` defines color/font/shadow tokens in `@theme inline` (lines 4–22) but no easing or duration tokens, and the stylesheet has no `prefers-reduced-motion` handling anywhere.

**2. Modals teleport.** Both modals unmount/mount with no transition. The onboarding modal is the first thing a first-time visitor sees.

```tsx
// frontend/components/onboarding/OnboardingModal.tsx:34,46-47 — current
if (!open) return null
...
<div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30 px-4">
  <div className="relative max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-xl border border-ink-border bg-white p-8 shadow-card">
```

```tsx
// frontend/components/output/OverwriteConfirm.tsx:10-13 — current
if (!open) return null
return (
  <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/30 px-4">
    <div className="w-full max-w-md rounded-lg border border-ink-border bg-white p-6 shadow-lg">
```

**3. No press feedback anywhere.** The shared button base and every hand-rolled button only transition colors; nothing responds to `:active`.

```tsx
// frontend/components/ui/Button.tsx:12-13 — current
const BASE =
  'transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/30 disabled:opacity-40'
```

**4. The propose card pops in.** The 「完成記事を生成しますか？」card — the single most important moment of the demo — appears with no entrance.

```tsx
// frontend/components/intent/PromptProposalCard.tsx:22-27 — current
<div
  className={`rounded-xl border bg-white p-3.5 text-xs transition ${
    pending
      ? 'border-accent/40 shadow-card'
      : 'border-ink-border opacity-60'
  }`}
>
```

## Target

All values below are exact; do not substitute.

```css
/* frontend/app/globals.css — add inside the existing @theme inline block */
--ease-out: cubic-bezier(0.23, 1, 0.32, 1);
--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
```

```css
/* frontend/app/globals.css — add after the .field-input block */
.pressable,
.pressable-card {
  transition:
    color 150ms ease,
    background-color 150ms ease,
    border-color 150ms ease,
    opacity 150ms ease,
    transform 160ms var(--ease-out);
}

.pressable:active:not(:disabled) {
  transform: scale(0.97);
}

.pressable-card:active:not(:disabled) {
  transform: scale(0.99);
}

.modal-backdrop {
  transition: opacity 200ms var(--ease-out);

  @starting-style {
    opacity: 0;
  }
}

.modal-panel {
  transition:
    opacity 220ms var(--ease-out),
    transform 220ms var(--ease-out);

  @starting-style {
    opacity: 0;
    transform: scale(0.97);
  }
}

.card-enter {
  transition:
    opacity 200ms var(--ease-out),
    transform 200ms var(--ease-out);

  @starting-style {
    opacity: 0;
    transform: translateY(6px) scale(0.98);
  }
}

@media (prefers-reduced-motion: reduce) {
  .pressable:active:not(:disabled),
  .pressable-card:active:not(:disabled) {
    transform: none;
  }

  .modal-panel,
  .card-enter {
    transition: opacity 200ms ease;
  }
}
```

Rationale for the executor:

- `@starting-style` animates entry on mount with zero JS/state; both modals and the propose card conditionally render, so entry fires on insertion. Exit stays instant (unmount) — accepted for v1; do NOT add mounted-state machinery.
- Press scale is 0.97 for compact controls, 0.99 for the two large workflow selector cards (a 0.97 scale on a ~350px card moves ~10px and reads as wobble).
- The custom classes are unlayered, so they win over Tailwind's layered utilities; existing `transition-colors` on the same elements becomes redundant but harmless. Do not remove it except where a step says so.
- Reduced motion keeps opacity fades (comprehension aids), drops all transform motion.

## Repo conventions to follow

- Tokens live in the `@theme inline` block of `frontend/app/globals.css` (exemplar: `--shadow-card`, line 21). Custom component classes live after it (exemplar: `.field-input`, line 50).
- Custom CSS already references theme vars with `var()` (exemplar: `body`, globals.css:35-39).
- Tailwind v4 class strings, 2-space indent, no inline comments, user-facing copy in Japanese only.

## Steps

1. `frontend/app/globals.css` — add the two easing tokens at the end of the `@theme inline` block; add the utility-class block and reduced-motion block after `.field-input`, exactly as in Target.
2. `frontend/components/ui/Button.tsx:13` — in `BASE`, replace `transition-colors` with `pressable`.
3. `frontend/components/onboarding/OnboardingModal.tsx` — append `modal-backdrop` to the overlay div (line 46) and `modal-panel` to the panel div (line 47). Append `pressable` to: close button (line 52), level option buttons (line 70), skip button (line 123), save button (line 130), chip buttons (line 163).
4. `frontend/components/output/OverwriteConfirm.tsx` — append `modal-backdrop` to the overlay (line 12), `modal-panel` to the panel (line 13), `pressable` to both buttons (lines 22, 29).
5. `frontend/components/intent/PromptProposalCard.tsx` — on the root div (line 23), replace the bare `transition` class with `card-enter`. Append `pressable` to the はい / いいえ buttons (lines 67, 75).
6. `frontend/components/workflow/WorkflowPanel.tsx` — append `pressable` to: model button (line 194), 切替 (line 365), ブリーフ候補を作る (line 429), 構成案を作る (line 444), 分析する (line 483), `ModeButton` (line 643), chip buttons (line 726). Append `pressable-card` to the two workflow selector cards (lines 320, 334).
7. `frontend/components/output/OutputEditor.tsx` — append `pressable` to: コピー (line 71), 保存 (line 81), 再生成 (line 116), `TabButton` (line 188).

## Boundaries

- Do NOT touch `app/slide/page.tsx`, `app/library/`, `components/library/`, `components/shell/NavTab.tsx`, the error toast in `app/page.tsx`, or the unused legacy components (`IntentColumn`, `IntentTextarea`, `StageBreadcrumb`, `CritiquePanel`, `DraftPreview`, `PlaceholderSkeleton`).
- Do NOT fix the zinc-token inconsistency in `OverwriteConfirm.tsx` (separate finding #8).
- Do NOT change markup structure, add dependencies, add exit animations, or introduce mounted-state hooks.
- Do NOT add stagger, bounce, or spring motion anywhere.
- If a cited line does not match the code found (drift since commit 55c83f5), STOP and report instead of improvising.

## Verification

- **Mechanical**: from repo root, `docker compose build frontend` completes successfully (containerized Next build; host npm is forbidden in this repo). Lint via a throwaway container with an anonymous `node_modules` volume, expect zero new errors.
- **Feel check**: `docker compose up -d --build frontend`, hard-refresh `http://localhost:3000`, then:
  - Clear `localStorage` and reload: the onboarding modal backdrop fades in and the panel settles from 97% scale — starts fast, no bounce. Closing is instant (accepted).
  - Hold any primary button pressed: it sits at 97% scale; release snaps back within ~160ms. Disabled buttons must not scale.
  - Press a workflow selector card: barely-visible 99% dip, no wobble.
  - Run a generation to the propose step: the 「完成記事を生成しますか？」card rises 6px into place over ~200ms, no overshoot.
  - DevTools → Rendering → emulate `prefers-reduced-motion: reduce`: modal and card entrances become pure fades; pressing buttons no longer scales.
  - DevTools Animations panel at 10% speed: modal panel opacity and scale reach their end values together (both 220ms, same curve).
- **Done when**: all feel checks pass and the containerized build is green.
