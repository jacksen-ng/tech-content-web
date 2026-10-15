# Implementation — GPT-6 Luna and Claude Sonnet 5.5 upgrade

- **Proposed branch:** current `main`; no branch switch. Commit and push only with the user's
  explicit Git approval for this task.

## Slices

1. Provider compatibility and defaults — `tcw-backend`.
   - `openai_provider.py`: `DEFAULT_MODEL = "gpt-6-luna"`; replace the two `startswith("gpt-5.6")`
     checks with one helper that matches the `gpt-5.6` and `gpt-6` prefixes.
   - `anthropic_provider.py`: `DEFAULT_MODEL = "claude-sonnet-5-5"`; docstring names Sonnet 5.5.
   - `core/config.py`: both defaults.
   - `tests/test_openai_provider.py`: run the existing parameter checks for `gpt-6-luna` as well as
     `gpt-5.6-luna`; keep the older-model check.
2. Labels and config docs — `tcw-frontend`, `tcw-cloud-infra`.
   - `ModelSelector.tsx` labels; `.env.example`; local `.env` `OPENAI_MODEL` line (value edit only).
   - CLAUDE.md (§1 picker mention, §8 OpenAI baseline), AGENTS.md (same baseline), tcw-backend
     SKILL.md model lines (both `.claude` and `.agents` copies).
3. Verify and roll out — `tcw-backend`, `tcw-cloud-infra`.
   - Live probes for both models in the backend container (agent-run, low-token).
   - Container checks and frontend build.
   - Scratchpad script for the user: inspect that `OPENAI_MODEL` exists in Production, refuse
     otherwise, then `vercel env update OPENAI_MODEL production` with `gpt-6-luna` (L-038).
   - Commit + push (only after explicit Git approval) to trigger the Git-integrated deploys; agent
     inspects deployments and runs production smoke checks.

## Authorized Tier-2 actions

- Edit the files listed above and this spec's files.
- Low-token paid live probes against the user's OpenAI and Anthropic projects.
- Docker-based backend checks and frontend build.
- Read-only Vercel inspection (env names, deployment status, logs) and production HTTP/browser smoke.
- Not authorized by this document: delete, dependency install, branch, commit, push, merge, rebase,
  reset, or the Production env write (user runs the script).

## Deviation log

- (none yet)
