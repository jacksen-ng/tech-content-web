# Design — model picker single-line labels

User-facing model names stay unchanged. No new copy, icons, or emoji are introduced.

## Flows
1. Click the current dark model trigger to open the existing popover above it.
2. Read either option on one line with its provider icon and a stable trailing selection column.
3. Select OpenAI or Claude; the popover closes and the trigger updates as it does today.
4. Reopen the popover; row width, height, and alignment remain stable in the new selected state.

## Layout & states
- Keep the popover `bottom-full`, `right-0`, and separated from the trigger by the existing margin.
- Replace the restrictive `200px` minimum-only sizing with content-driven width plus a compact minimum.
- Keep option labels `whitespace-nowrap` so the model name never becomes a two-line row.
- Give every option the same three visual columns: fixed provider icon, content-sized label, and fixed
  check slot. The unselected row keeps an invisible check placeholder so it reserves identical space.
- Preserve the existing selected background, hover background, focus ring, type size, padding, rounded
  corners, border, and shadow.
- Loading, empty, and error states remain n/a because the options are static. Disabled behavior remains
  owned by the trigger and current component state.

## Copy
- `OpenAI GPT-5.4 nano` — unchanged.
- `Claude Sonnet 5` — unchanged.
- `モデル` — unchanged outside this component.

## Decided by user
- Use content-driven width, single-line labels, and a reserved check column.
- Keep the existing compact popover and trigger styling rather than making the menu full-row width.
