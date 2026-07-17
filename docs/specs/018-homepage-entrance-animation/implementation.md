# Implementation — Homepage entrance animation

- **Proposed branch:** `codex/homepage-entrance-animation` — creating it remains a separate git action
  requiring explicit approval.

## Slices

1. **Accessible hero entrance component** → add a focused server-rendered homepage entrance component that
   renders the semantic two-line `h1` and exposes stable classes for navigation/orb/title keyframes →
   `frontend/components/home/` → `tcw-frontend`.
2. **Homepage integration and final-state styling** → use the entrance component from `HomePage`, expose the
   marketing navigation wrapper needed for animation without changing its content or destinations, and add
   focused mask/highlight/fallback styles → `frontend/components/home/HomePage.tsx`,
   `frontend/components/home/MarketingNavigation.tsx`, `frontend/app/globals.css` → `tcw-frontend`.
3. **Verification record** → execute `testing.md` in Docker/browser order, capture stable desktop evidence,
   inspect reduced-motion behavior where supported, and write `testresults.md`; run focused local
   quality/security checks and record unavailable formal gates → spec docs → `harness-engineering`,
   `tcw-frontend`.

## Authorized Tier-2 actions

- Create and edit the focused homepage components, homepage CSS, and this spec set.
- Use existing frontend CSS capabilities; no manifest or lockfile edit is authorized.
- Run Docker-based build and lint, recreate the frontend container, and perform browser verification.
- Capture test-only screenshots under this spec directory if needed for evidence.
- No backend edit, research-content change, deployment, git action, file deletion, or package installation is
  authorized.

## Deviation log

- Replaced the planned `motion/react` implementation for the first-viewport entrance with CSS keyframes after
  server-render inspection showed that Motion serialized hidden initial opacity/transform values into the HTML.
  The approved choreography and timing are unchanged; CSS preserves a visible no-JavaScript fallback and uses
  `prefers-reduced-motion` for the immediate static state. No dependency changed.
