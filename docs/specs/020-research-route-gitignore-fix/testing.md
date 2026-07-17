# Testing — 020-research-route-gitignore-fix

- **Status:** implemented
- **Spec:** 020-research-route-gitignore-fix

## Slice 1 — gitignore semantics (local, before any git action)
1. Swallowed files are no longer ignored — run
   `git check-ignore frontend/app/research/page.tsx frontend/components/research/ResearchPage.tsx`;
   expect empty output / exit 1.
2. Root research data stays ignored — run `git check-ignore research/README.md`; expect it listed.
3. Qiita data stays ignored — run `git check-ignore qiita-ai-coding-analysis/data/features.csv`; expect it listed.
4. `docs/research/**` stays tracked and unaffected — run `git status --porcelain docs/research`;
   expect no changes (still committed, not newly ignored).

## Slice 2 — deployed route (after approved push + CI deploy)
1. Deploy workflow for the fix commit completes successfully — `gh run list` shows the new
   "Deploy frontend to Cloud Run" run green.
2. `https://tech-content-frontend-dehga6lnuq-an.a.run.app/research` returns 200 and renders the
   research page — verify in browser: hero title visible, sections render on scroll.
3. Homepage "研究について" click navigates to the research page (no 404) — verify in browser.
