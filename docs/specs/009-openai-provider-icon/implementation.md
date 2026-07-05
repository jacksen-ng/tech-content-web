# Implementation — OpenAI provider icon

- **Proposed branch:** `codex/openai-provider-icon`

## Slices
1. **Dependency and icon swap** → `frontend/package.json`, `frontend/package-lock.json`, `frontend/components/workflow/WorkflowPanel.tsx` → `tcw-frontend`

## Authorized Tier-2 actions
- Add `react-icons@5.7.0` to frontend dependencies using npm inside a Docker Node environment.
- Replace the `Bot` import and JSX usage in `WorkflowPanel` with `BsOpenai`.
- Run Docker-based frontend build verification.
- Run a supply-chain check for the new dependency.
- Run a browser smoke check against the local app.
- Record verification results in `testresults.md`.

## Deviation log
None.
