# Fallback — Homepage entrance animation

Written before implementation. Every git action or delete in a real rollback still requires its own explicit
approval.

## Blast radius

- A client-animation or hydration regression could hide the title or navigation, leave them partially transparent,
  shift the centered layout, or make links briefly unavailable.
- Incorrect mask or gradient styling could clip Japanese glyphs, break the intentional line boundary, or make the
  second line unreadable.
- Incorrect reduced-motion handling could expose users to translation, scale, or sweep animation despite their
  operating-system preference.
- Excessive or looping animation could distract from the thesis message or consume unnecessary rendering resources.
- Below-fold content, backend behavior, persisted workspace state, and research content are otherwise unaffected.

## Detection

- A hard reload leaves the title, navigation, or orbs invisible or moving after approximately one second.
- The 1280 × 720 screenshot wraps or clips the approved title, moves product content above the fold, or changes the
  navigation layout.
- Browser DOM/computed styles show an infinite animation or active transform after the entrance settles.
- Reduced-motion emulation still produces transforms, scale changes, a reveal mask, or highlight sweep.
- Browser console reports hydration, route, or client-animation errors.
- Docker build, focused lint, repository lint reporting, or route regressions fail.

## Rollback procedure

1. Stop before deployment and record the failing criterion plus screenshot, console, or build evidence.
2. Revert the homepage integration to the static `MarketingNavigation` and `HeroSection` rendering from spec 017;
   any git revert waits for separate approval.
3. Remove the entrance-only class usage and restore the existing static title/orb CSS through focused edits; deleting
   a newly created component file requires separate approval.
4. Re-run the affected `testing.md` slice, then rerun Docker build/recreate and browser regression checks for `/`,
   `/research`, and `/workspace`.
5. If a deployed revision fails, route traffic to the previous known-good Cloud Run revision only after separate
   deployment approval; no deployment action is included in this task.

## Verified

- [ ] Procedure actually executed or rehearsed at least once.
