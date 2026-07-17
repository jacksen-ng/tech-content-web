# Design — Homepage entrance animation

All user-facing copy stays Japanese. No new copy, icon, or decorative container is introduced.

## Flows

### Normal-motion homepage entry

1. The user opens or reloads `/`.
2. The fixed navigation fades into its resting position during the opening portion of the sequence.
3. The left and right ambient orbs fade and scale into their existing resting geometry.
4. The first title line rises a short distance and fades into view through an overflow-hidden line mask.
5. The second title line follows with a short stagger and retains its existing charcoal-to-indigo gradient.
6. One restrained light sweep crosses the second line and stops.
7. All elements remain completely still in their current final layout; ordinary scrolling continues.

### Reduced-motion homepage entry

1. The user opens or reloads `/` with `prefers-reduced-motion: reduce` enabled.
2. Navigation, orbs, and both title lines render immediately in their final static state.
3. No mask translation, scale transition, or gradient sweep runs.

## Layout & states

### Marketing navigation

- Final layout, links, hit targets, fixed positioning, backdrop, focus treatment, and current-page behavior remain
  exactly as defined by spec 017.
- Normal motion starts slightly above or below full opacity and settles without changing the bar's measured size.
- The effect does not block pointer or keyboard interaction.

### Ambient orbs

- Reuse `.home-orb-left` and `.home-orb-right`; do not add a third decorative element.
- Each orb starts transparent and slightly reduced in scale, then settles into the current position and size.
- The right orb may trail the left by a small amount to avoid a mechanically simultaneous entrance.
- Orbs stop moving after entry and remain visually subordinate to the title.

### Title

- Preserve the exact two visual lines:
  1. `AI コーディングの経験を、`
  2. `読まれる技術記事へ。`
- Each phrase is represented by its own block-level line inside an overflow-hidden reveal wrapper so animation
  cannot reintroduce phrase-level wrapping.
- Both lines rise only a short distance with opacity; no character-by-character animation, blur, bounce, spring,
  or layout-changing scale is used.
- The second line keeps the existing text gradient. Its one-time highlight is clipped to the glyphs and has low
  contrast so it reads as polish rather than an alert.

### Timing

- Navigation begins first and settles quickly.
- Orbs begin near the navigation entrance and settle behind the title.
- Title line one begins after a short initial delay; title line two follows by roughly 0.1–0.15 seconds.
- The highlight sweep begins only after line two is substantially visible.
- The sequence reaches its complete, non-moving state in approximately 0.9 seconds.

### Stable and failure behavior

- There is no loading, empty, or recoverable error state.
- If client animation is unavailable, server-rendered semantic content remains present and the visual fallback is
  the current static homepage.
- The first viewport boundary and centered title placement remain unchanged after the sequence settles.

## Copy

- Homepage title line one: `AI コーディングの経験を、`
- Homepage title line two: `読まれる技術記事へ。`
- No additional user-visible copy.

## Decided by user

- Use option 1, the lightweight layered entrance.
- Animate the navigation, title lines, and existing ambient orbs.
- Include one subtle highlight sweep on the second title line.
- Keep the opening calm, short, non-looping, and compatible with reduced-motion preferences.
