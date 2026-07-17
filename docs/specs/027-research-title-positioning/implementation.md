# Implementation — Shorten research title and consolidate positioning

- **Proposed branch:** main; no branch action is authorized by this spec.

## Slices

1. Update the `ResearchHero` title in `frontend/components/research/ResearchPage.tsx`.
2. Replace `POSITIONING_TABLE` with the approved five-row comparison and simplify
   `ResearchPositioning` to one table, one why-Qiita sentence, and one disclaimer.
3. Remove the no-longer-rendered `GAP_EXAMPLES` and `WHY_QIITA` constants and both redundant card
   groups. No CSS change is expected.
4. Execute `testing.md` and write `testresults.md`.

## Authorized Tier-2 actions

After spec approval: the scoped component edit, container-based build/lint, browser verification,
and spec/test-result updates. No Git action, deployment, dependency change, or file deletion.

## Deviation log

(empty)
