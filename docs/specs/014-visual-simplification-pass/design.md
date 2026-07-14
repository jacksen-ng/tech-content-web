# Design — Visual simplification pass

All user-facing copy stays Japanese. No emoji are used.

## Principle
The pass is subtractive: one frame instead of two, one message instead of several labels, and one
continuous top edge instead of a floating navigation object.

## Transparent navigation

### Homepage
- Navigation spans the viewport width at the top and remains visually integrated with the hero.
- Remove the centered max-width capsule, outer border, large radius, shadow, and floating top offset.
- Keep brand, three anchor links, and the workspace CTA.
- Use transparent or near-transparent fill, light backdrop blur, and a single low-contrast bottom line.
- CTA may remain a dark compact capsule because it is an action, not a container.

### Application
- Shared navbar spans the full shell width with no side/top margin or rounded outer frame.
- Brand, three routes, and settings retain the same positions and behavior.
- Navigation group loses its large background capsule. Active route uses a subtle tinted background or
  quiet underline-level tonal cue, not a raised white pill with shadow.
- The content area begins directly below the bar and keeps modest outer page padding.

## Workspace
- `workspace-frame` becomes the single outer `app-panel`.
- `WorkflowPanel` and `OutputColumn` become borderless internal regions.
- Left region keeps its fixed width and scroll behavior; right region stays flexible.
- A single low-contrast vertical divider separates regions.
- Only the parent owns radius, shadow, border, and overflow clipping.
- Provider row, toolbar, revision row, editor canvas, workflow cards, and all existing inner surfaces
  retain their spec-013 styling.

## Homepage copy reduction

### Remove
- Hero eyebrow `AI コーディング記事のための執筆支援`.
- Product-preview footer note `Scroll to explore`.
- Section eyebrow `AI コーディングに特化`.
- Principle numbers `01`, `02`, `03`.
- Workflow eyebrow `2つの書き方`.
- Workflow-card labels `FROM AN IDEA`, `FROM A DRAFT`.
- Research eyebrow `研究としての設計`.
- Final-CTA eyebrow `次の記事へ`.
- Footer descriptive sentence and final standalone `Tech Content` microcopy.

### Keep and shorten
- Hero title remains unchanged.
- Hero body becomes one concise sentence, without a forced two-line explanation.
- Specialization section keeps its heading and one short paragraph.
- Principle cards keep titles and descriptions, each limited to one short sentence.
- Workflow cards keep Japanese titles, one concise description, and the three-step rails.
- Research panel keeps its heading, one concise paragraph, qualitative items, and CTA.
- Final CTA keeps its heading, one short sentence, and workspace action.
- Footer keeps brand and three route links only.

## States and accessibility
- Transparent headers maintain readable contrast over every route background.
- Keyboard focus remains visible on all navigation links, CTA, and settings.
- Sticky/fixed behavior does not cover anchor targets or internal route content.
- Workspace panel clipping does not hide modals, errors, scrollbars, or focus rings.
- Reduced-motion behavior from previous specs remains unchanged.

## Decided by user
- Merge Workspace into one outer work surface.
- Remove excessive homepage microcopy.
- Use one full-width transparent navbar treatment for homepage and application routes.
