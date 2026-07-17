# Implementation — Homepage focus entrance and navbar CTA

- **Proposed branch:** `codex/homepage-focus-entrance-navbar-cta` — creating it remains a separate
  git action requiring explicit approval.

## Slices

1. **Shared public navigation hierarchy** → render a right-aligned secondary research link and primary
   workspace action from `MarketingNavigation`, preserving current-page semantics and shared use on `/`
   and `/research` → `frontend/components/home/MarketingNavigation.tsx`,
   `frontend/app/globals.css` → `tcw-frontend`.
2. **Focus entrance replacement** → remove the rise and highlight-sweep keyframes, add the approved
   opacity/blur/scale focus animation, retain the two fixed title lines, and update reduced-motion rules
   → `frontend/components/home/HeroEntrance.tsx`, `frontend/app/globals.css` → `tcw-frontend`.
3. **Verification record** → run `testing.md` in Docker/browser order, capture desktop evidence, inspect
   raw server HTML, and record focused quality/security checks and unavailable formal gates →
   spec docs → `harness-engineering`, `tcw-frontend`.

## Authorized Tier-2 actions

- Edit the focused shared navigation, hero component if needed, homepage CSS, and this spec set.
- Use existing `lucide-react` and CSS capabilities; no manifest or lockfile edit is authorized.
- Run Docker build/lint, recreate the frontend container, and perform browser verification.
- Capture test-only screenshot evidence under this spec directory.
- No backend edit, research-copy edit, deployment, git action, file deletion, or package installation is
  authorized.

## Deviation log

None.
