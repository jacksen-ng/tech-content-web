# Design — Homepage focus entrance and navbar CTA

All user-facing copy stays Japanese. No emoji or additional explanatory copy is introduced.

## Flows

### Homepage entry

1. The user opens or reloads `/`.
2. The fixed public navigation softly fades into its resting state.
3. Both ambient orbs fade and expand into the existing background positions.
4. The first title line changes from slightly blurred, transparent, and subtly reduced to crisp,
   opaque, and full scale.
5. The second title line follows after a short stagger using the same focus treatment.
6. All entrance motion stops; ordinary scrolling continues.

### Public navigation

1. The user sees the brand on the left.
2. On the right, `研究について` appears as the secondary text action.
3. `記事を書き始める` appears beside it as the primary black pill action.
4. The research action opens `/research`; the primary action opens `/workspace`.
5. `/research` retains the same two actions and gives only the research link a quiet current-page state.

### Reduced motion

1. With `prefers-reduced-motion: reduce`, navigation, orbs, and title lines render immediately in
   their final crisp state.
2. No opacity entrance, blur, or scale animation runs.

## Layout & states

### Shared public navigation

- Preserve the existing fixed full-width bar, brand position, backdrop, height, and focus visibility.
- Add one compact right-aligned action group.
- `研究について` is visually subordinate: transparent background, dark text, restrained hover state.
- `記事を書き始める` is the single primary black pill and includes a small existing arrow icon.
- The action group remains inside the current navigation width and does not become a detached container.
- On `/research`, current-page styling applies only to `研究について`; the workspace action remains primary.

### Homepage focus entrance

- Title line one: `AI コーディングの経験を、`
- Title line two: `読まれる技術記事へ。`
- Both lines retain their block-level phrase boundary.
- Initial normal-motion state: low opacity, approximately `8–12px` blur, and approximately `0.98` scale.
- Final state: full opacity, no blur, and scale `1`.
- No translation, bounce, spring, per-character motion, or highlight sweep.
- The second line starts shortly after the first; the total sequence remains around one second.
- The two existing orbs use opacity and scale only and remain static after entry.

### Stable and failure behavior

- Critical semantic content remains visible in raw server HTML without hydration.
- Reduced-motion CSS removes all entrance animation.
- If animation CSS fails, the semantic title and navigation structure remain available.
- Below-fold `ScrollReveal`, title centering, and the first-fold boundary remain unchanged.

## Copy

- Secondary navigation: `研究について`
- Primary navigation: `記事を書き始める`
- Homepage title line one: `AI コーディングの経験を、`
- Homepage title line two: `読まれる技術記事へ。`

## Decided by user

- Replace the previous entrance with option 1, the focus entrance.
- Add `記事を書き始める` to the public navbar.
