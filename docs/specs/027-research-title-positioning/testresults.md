# Test Results — Shorten research title and consolidate positioning

- **Spec:** 027-research-title-positioning
- **Run date:** 2026-07-17
- **Result:** all changed-scope criteria passed; repository-wide lint remains red on inherited findings

## Per criterion

| Slice / criterion | Method | Result | Evidence |
| --- | --- | --- | --- |
| Exact title | Source scan, SSR `curl`, browser DOM | pass | DOM text is `AIコーディング記事のコミュニティ反応分析と執筆支援`; SSR contains both phrases |
| Stable title lines | Browser at 1280 × 720 | pass | Two text-node rectangles: line 1 top 321/bottom 399; line 2 top 395/bottom 472; screenshot shows no mid-word split |
| One table / five rows | Browser DOM | pass | `tableCount=1`, `rowCount=5`; labels match 対象分野 / 言語圏 / 対象プラットフォーム / 著者要因の扱い / 執筆支援への接続 |
| Bounded positioning copy | Browser DOM and screenshot | pass | Lead says Japanese article-community research is limited within the search scope; disclaimer explicitly rejects a nonexistence claim |
| Redundant blocks removed | Browser DOM | pass | Section 04 `cardCount=0`; no second compare table |
| Other research content preserved | Browser DOM and SSR scan | pass | All section headings remain; `ΔR² = 0.071` remains rendered |
| Production build | `docker compose build frontend` | pass | Next.js compiled, TypeScript passed, 8 static pages generated including `/research` |
| Running container | `docker compose up -d --build frontend` | pass | `tcw-frontend` recreated and started before browser verification |
| Project-wide lint | `docker run --rm tcw-frontend-lint:local npm run lint` | inherited red | Five existing `react-hooks/set-state-in-effect` errors and two existing unused-parameter warnings outside the changed file |
| Changed-file lint | `docker run --rm tcw-frontend-lint:local npx eslint components/research/ResearchPage.tsx` | pass | Exit 0, no output |
| Focused correctness/security scan | `rg` plus manual review | pass | No unsafe HTML, dynamic evaluation, storage, network call, environment/secret access, dependency change, or new numeric claim in the changed component |

## Quality and security gates

The project-preferred `/code-review` and `/security-review` gates are not callable in the current
tool surface. Per L-004, they are recorded as unavailable rather than passed. Focused source review,
container build/lint, SSR inspection, and browser verification were run as the local fallback.

## Failures & follow-up

No changed-scope failure. The repository-wide lint findings are inherited and remain outside this
spec; changed-file lint passed.
