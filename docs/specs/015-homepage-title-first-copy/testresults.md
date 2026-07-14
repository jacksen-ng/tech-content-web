# Test Results — Homepage title-first copy

- **Spec:** 015-homepage-title-first-copy
- **Run date:** 2026-07-14
- **Result:** acceptance criteria passed; formal review gates unavailable and repository lint baseline remains red

## Per criterion

| Criterion | Method | Result | Evidence |
|---|---|---|---|
| Hero copy | Browser DOM and full-page screenshot | pass | Hero title and both actions remain; the supporting sentence is absent. |
| Section copy | Browser DOM and focused source scan | pass | Specialization, workflow, research, and final-CTA external supporting paragraphs are absent. |
| Workflow steps | Browser DOM and source scan | pass | No `.home-step-rail`, step number, step label, or `steps` prop remains. |
| Card descriptions | Browser DOM text checks | pass | Principle, workflow, and research-item descriptions remain visible. |
| Composition | Full-page desktop screenshot | pass | Headings flow directly into cards or actions without broken empty text slots. |
| Navigation regression | Browser link inspection | pass | Homepage anchors and Workspace, Library, and Style Guide destinations remain unchanged. |
| Production build | `docker compose build frontend` | pass | Next.js compiled, type-checked, and prerendered all routes. |
| Running frontend | `docker compose up -d --build frontend` and `docker compose ps frontend` | pass | Frontend container was recreated and is running on port 3000. |
| Focused lint | Builder-image ESLint on `HomePage.tsx` | pass | Exit 0 with no output. |
| Repository lint baseline | Builder-image project lint | residual | Same five inherited `set-state-in-effect` errors and two unused-prop warnings; no new category. |
| Browser console | Browser log inspection | pass | No error entries. |
| Red-line scans | Manifest diff and focused `rg` | pass | No dependency, unsafe HTML, fabricated score, or backend change. |

## Quality-gate notes

- `/code-review` and `/security-review` are not callable in the current tool surface. Focused local
  source, build, lint, browser, console, and red-line checks were completed, but formal gates are not
  reported as passed.
- Repository-wide lint remains red only for the recorded inherited baseline; the changed component
  passed focused lint.

## Failures and follow-up

No acceptance criterion failed. The rollback procedure was reviewed but not executed because no
fallback condition occurred.
