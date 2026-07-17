# Requirement — Fix deployed /research 404 (gitignore swallows frontend research files)

- **Status:** implemented
- **Spec:** 020-research-route-gitignore-fix

## Problem / why now
Clicking "研究について" on the deployed homepage lands on a 404. Root cause: `.gitignore` line
`research/` has no leading slash, so it matches every directory named `research` at any depth —
including `frontend/app/research/` and `frontend/components/research/`. Those two files were never
committed; CI builds the Docker image from the git checkout, so the deployed Next.js app has no
`/research` route. Local Docker builds use the working tree (files present), which is why spec 017
verification passed locally while production 404s. The `!docs/research/` negations added in
dc363ca were a partial workaround for the same root cause that missed the frontend directories.

## In scope
- Anchor the ignore pattern to the repo root: `research/` → `/research/`.
- Remove the now-redundant `!docs/research/` and `!docs/research/**` negation lines.
- Commit the two previously swallowed files: `frontend/app/research/page.tsx`,
  `frontend/components/research/ResearchPage.tsx`.
- Push to `main` so the frontend deploy workflow rebuilds and `/research` goes live.

## Out of scope
- Any change to the research page content, design, or navigation (approved in specs 016/017).
- Any change to what stays local: root `research/` data, `qiita-ai-coding-analysis/data/`.
- Refactors of other `.gitignore` entries.

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** no code change; two existing, already-designed files enter version control. n/a for design.
- **Backend/API:** n/a.
- **Data/DB:** root `research/` (local-only crawler data) must remain ignored — the anchored
  pattern preserves this. Verified by scan: no other needed files are swallowed by this pattern.
- **Cross-cutting:** deploy is triggered automatically by pushing `frontend/**` changes; blast
  radius limited to the `/research` route and `.gitignore` semantics.

## Acceptance criteria
1. `git check-ignore frontend/app/research/page.tsx frontend/components/research/ResearchPage.tsx` returns nothing.
2. Root `research/` and its contents are still ignored; `docs/research/**` stays tracked.
3. After push + deploy, `https://tech-content-frontend-dehga6lnuq-an.a.run.app/research` renders
   the research page (nav from homepage "研究について" works, sections visible).

## Delegated decisions
- Remove the two `!docs/research/` negation lines rather than keep them: with the pattern anchored
  to the root they are dead weight, and keeping them would mask future pattern regressions.

## Open questions
(none)
