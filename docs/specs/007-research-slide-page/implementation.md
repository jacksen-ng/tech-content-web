# Implementation — research slide page

- **Proposed branch:** current branch only unless the user explicitly approves a branch operation.

## Slices
1. **Static slide route** → `frontend/app/slide/page.tsx` → **tcw-frontend**
   - Add a client component page at `/slide`.
   - Store slide data in a local array.
   - Implement previous/next state and keyboard navigation.
   - Keep copy Japanese and code identifiers English.

2. **Presentation styling** → `frontend/app/slide/page.tsx` and existing global theme classes → **tcw-frontend**
   - Use existing Tailwind classes and theme tokens.
   - Keep stable 16:9 dimensions with responsive constraints.
   - Avoid new dependencies and global CSS unless needed.

3. **Verification docs** → `docs/specs/007-research-slide-page/testresults.md` → **harness-engineering**
   - Record Docker build/lint behavior and browser verification.

## Authorized Tier-2 actions
- Add `frontend/app/slide/page.tsx`.
- Add or update `docs/specs/007-research-slide-page/testresults.md`.
- Run Docker-based frontend build/lint and browser verification.

Not authorized:
- Backend changes.
- Dependency additions or lockfile changes.
- Git actions.
- Deletes or overwrites.
- Any fabricated numerical research result or engagement prediction surface.

## Deviation log
- User requested a design refinement after first browser review. Ordinary content slides now use numbered argument rows with a left rule instead of dot bullets/cards. Analysis and system slides keep structured blocks, with less clutter inside each card.
- User requested less empty white space and wider text usage. Short slides now use a minimum-height presentation card instead of stretching to the full viewport, and ordinary numbered rows use the full slide width when no side note is present.
