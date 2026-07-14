# Design — Unified application visual system

All user-facing copy stays Japanese. No emoji are used; icons come from existing `lucide-react` and
provider-identification dependencies.

## Shared design language
- **Background:** internal routes sit on the same warm near-white base as the homepage, with restrained
  radial ambient light only where it aids hierarchy.
- **Surfaces:** primary work surfaces use white or warm translucent fills, 18–24px radii, subtle
  hairlines, and broad low-opacity shadows.
- **Typography:** application headings gain stronger scale and tighter tracking; operational labels
  remain compact and quiet.
- **Accent:** indigo is reserved for active navigation, focus, AI-assisted states, and progress, not
  used as a generic decoration on every border.
- **Controls:** buttons and tabs use consistent capsule or 10–12px shapes with clear hover, focus,
  disabled, active, and streaming states.
- **Density:** the workspace remains denser than the homepage but gains breathing room through an
  outer canvas, grouped panels, and fewer full-width divider lines.

## Shared application shell
- Full-height application routes use a warm canvas with a compact translucent header inset from the
  top and sides.
- The brand uses the homepage's circular `T` mark and links to `/`.
- Navigation sits in a soft capsule; the active route uses a white raised pill and dark text instead of
  an underline at the bottom edge.
- Settings becomes a circular quiet control with a visible focus state.
- The content area has 14–18px outer padding and allows each route to own its scrolling surface.

## Workspace

### Entry state
- The workspace uses two rounded panels separated by a visible gutter instead of a single page split
  by a hard full-height border.
- Left panel heading: `どのように始めますか？` with a concise explanation.
- Workflow cards retain the actions `既存の記事を改善` and `新しく記事を作る`, using the homepage's
  workflow-card language: icon tile, stronger heading, short description, and directional affordance.
- The fixed provider footer becomes a softly separated model row within the left-panel surface.

### Active workflow
- Workflow header is a compact identity block with a quiet switch action.
- Form sections use consistent labels, warm inputs, 12px radii, and grouped spacing rather than a stack
  of visually identical rectangles.
- AI suggestion and workflow result surfaces use pale-indigo fill, a single accent icon, and calm
  hierarchy. Internal structured action text remains hidden.
- Loading states preserve the approved Japanese labels and use a restrained animated indicator with
  reduced-motion coverage.

### Editor
- Right panel includes a compact title row, raised Edit/Preview segmented control, capsule actions,
  and a distinct revision row that reads as secondary to the editor.
- Empty edit and preview states gain an editorial canvas feeling through constrained width, warm
  background contrast, and clearer instruction copy without changing the actual textarea.
- Generated Markdown preview remains the canonical content view and keeps all source rendering.
- Streaming, disabled, save status, comparison details, and error surfaces use the same shared tokens.

## Library
- Page header uses an eyebrow `EDITORIAL SOURCES`, large `ライブラリ` heading, and a concise Japanese
  explanation in a two-column editorial header.
- Publisher columns become distinct source groups with a small numbered/source badge, publisher name,
  caption, and count.
- Populated article cards use a soft raised surface, clear title hierarchy, source/date metadata, and
  an external-link affordance.
- Loading uses understated skeleton cards matching final geometry.
- Empty state uses one purposeful source card per publisher, not repeated fake content cards.
- Error state remains local to each source and includes no invented retry behavior.

## Style Guide
- Page header uses an eyebrow `WRITING SYSTEM`, large `スタイルガイド` heading, and copy that frames
  the future page as reusable AI-coding article structures rather than generic prompt tricks.
- The repeated six-card placeholder grid is replaced with a single large preparation panel containing:
  - A layered-document icon treatment.
  - Heading: `執筆パターンを準備しています`.
  - Copy explaining that future patterns will cover brief design, outline decisions, examples, and
    revision approaches.
  - Three non-interactive preview labels: `ブリーフ設計`, `構成パターン`, `改善の観点`.
- No disabled or fake Copy buttons are shown.

## Onboarding and confirmation overlays
- Backdrop uses soft neutral blur; modal panel uses the internal surface radius and shadow.
- Modal heading, field groups, selection chips, footer, and primary/secondary actions inherit the new
  application tokens.
- Copy, field values, optional behavior, local-storage key, dismiss behavior, and submit behavior remain
  unchanged.
- Overwrite confirmation becomes a compact decision panel with clear destructive hierarchy but no red
  alarm styling for a routine replacement action.

## Slide outer shell
- Shared application navbar remains unchanged from other internal routes.
- Slide page background uses the warm app canvas; its local title and page count sit in a floating
  toolbar rather than a full-width divider strip.
- The slide canvas receives a larger radius, quieter ambient shadow, and more intentional surrounding
  space. Existing internal slide content classes and composition remain unchanged.
- Bottom controls become a floating compact rail. Keyboard, first, previous, next, disabled, and page
  count behavior remain identical.

## States and accessibility
- All links, buttons, fields, tabs, chips, and modal controls have visible keyboard focus.
- Disabled controls remain readable and clearly inactive without disappearing.
- Streaming and loading information remains textual; color and motion are not the only signals.
- Existing semantic headings, labels, external-link behavior, modal semantics, and textarea behavior
  are preserved or strengthened.
- New transitions and loading accents honor `prefers-reduced-motion`.

## Decided by user
- Apply the homepage visual language to the core product pages and shared overlays.
- Harmonize only the Slide outer shell; preserve slide content and layout.
