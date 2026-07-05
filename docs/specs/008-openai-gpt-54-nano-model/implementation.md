# Implementation — OpenAI GPT-5.4 nano model

- **Proposed branch:** `codex/openai-gpt-54-nano-model`

## Slices
1. **Model-string update** → `backend/core/config.py`, `backend/agents/providers/openai_provider.py`, `.env`, `.env.example`, `frontend/components/workflow/WorkflowPanel.tsx`, `.agents/skills/tcw-backend/SKILL.md` → `tcw-backend`, `tcw-frontend`

## Authorized Tier-2 actions
- Edit the listed files to replace active GPT-4o defaults, local model overrides, skill context, and display text with GPT-5.4 nano equivalents.
- Run Docker-based build verification for backend and frontend.
- Run source scans needed to prove no active runtime/default/UI GPT-4o references remain.
- Record verification results in `testresults.md`.
- Update this spec's status and deviation log after implementation.

## Deviation log
Added `.env` to the edited file set because the existing local override would otherwise keep the running app on GPT-4o even after code defaults changed. Only the `OPENAI_MODEL` line is in scope.
