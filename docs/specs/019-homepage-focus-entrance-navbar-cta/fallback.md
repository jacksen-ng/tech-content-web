# Fallback — Homepage focus entrance and navbar CTA

Written before implementation. Every git action or delete in a real rollback still requires separate
explicit approval.

## Blast radius

- A navigation layout regression could crowd, hide, or misroute either public action.
- Incorrect current-page styling could make both navigation actions appear primary or obscure the research
  state.
- Incorrect focus keyframes could leave the title blurred, transparent, scaled, or difficult to read.
- A reduced-motion or SSR fallback regression could hide critical title or navigation content.
- Backend behavior, research copy, and persisted workspace state are unaffected.

## Detection

- `/` or `/research` is missing either action, shows duplicate actions, or routes to the wrong destination.
- The public navbar wraps, clips, or becomes detached at the supported desktop viewport.
- The title remains blurred/scaled after approximately one second or computed styles show vertical
  translation or the removed highlight-sweep animation.
- The title wraps incorrectly or product content crosses the first fold.
- Raw server HTML contains hidden inline styles, reduced-motion rules fail, browser console logs errors,
  or Docker/lint checks fail.

## Rollback procedure

1. Stop before deployment and record the failed criterion with screenshot, console, or build evidence.
2. Restore the previous single research-action navbar through focused component/CSS edits; any git revert
   requires separate approval.
3. Restore the previous verified spec-018 animation CSS through focused edits if the focus animation is the
   failing slice.
4. Re-run the affected test slice, Docker build/recreate, and browser checks for `/`, `/research`, and
   `/workspace`.
5. If a deployed revision fails, route traffic to the previous known-good Cloud Run revision only after
   separate deployment approval.

## Verified

- [ ] Procedure actually executed or rehearsed at least once.
