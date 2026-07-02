# Test Results — research slide page

- **Date:** 2026-07-02
- **Status:** completed with pre-existing lint findings

## Static checks
- Added `frontend/app/slide/page.tsx`.
- Added no package, lockfile, backend, or workflow changes.
- Static search found no forbidden prediction or score wording in the page implementation.
- The slide content is Japanese and describes the research plan without fabricated regression results, coefficients, percentages, or predicted likes.

## Docker checks
- Initial `docker compose build frontend` reached a successful Next.js build and generated `/slide`, but failed at final image copy because Docker disk space was exhausted.
- After explicit user approval, ran `docker builder prune -f` to clear Docker build cache.
- Re-ran `docker compose build frontend`: passed. Next.js production build and TypeScript completed successfully inside Docker, with `/slide` listed as a static route.
- Ran builder-stage lint inside Docker:
  - `docker build -f frontend/Dockerfile --target builder --build-arg NEXT_PUBLIC_API_URL=http://localhost:8000 -t tcw-frontend-builder:research-slide-page frontend`
  - `docker run --rm tcw-frontend-builder:research-slide-page npm run lint`
  - Lint still fails on existing unrelated findings in `frontend/app/page.tsx`, `frontend/components/onboarding/OnboardingModal.tsx`, `frontend/components/output/OutputEditor.tsx`, `frontend/hooks/useUserProfile.ts`, and deferred critique components.

## Browser verification
- Ran the rebuilt frontend image on `http://localhost:3112`.
- Opened `http://localhost:3112/slide`.
- Verified first slide:
  - Title is visible.
  - Progress shows `01 / 09`.
  - No `いいね予測`, `エンゲージメントスコア`, or `p-value` text is visible.
- Verified navigation:
  - `次へ` advances the deck.
  - Right-arrow advances the deck.
  - Left-arrow moves back.
- Verified slide 8:
  - Progress shows `08 / 09`.
  - Workflow visual includes `アイデア / メモ`, `ブリーフ候補`, `構成案`, `Markdown下書き`, and `編集・再生成`.
  - Body height matches viewport height; the slide is presentation-readable without page scrolling at the tested viewport.
- Browser console check after visual verification: no errors or warnings reported.

## Design refinement verification
- User flagged the dot bullets as visually cramped on ordinary content slides.
- Updated ordinary slides to use numbered rows instead of dot bullets/cards.
- Updated analysis/system detail lists to use subtle left rules instead of small dots.
- User then flagged excessive white space and unnecessary wrapping caused by a reserved empty side column.
- Updated short slides to use a minimum-height presentation card and full-width numbered rows when there is no side note.
- Re-verified by rebuilding and browser-inspecting the slide page after each refinement.
