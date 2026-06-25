# Implementation — backend engagement levers in content prompts

- **Proposed branch:** `feat/engagement-levers-prompts` (creating it is a git action, approved per-action at Phase 8)

## Slices
1. **Inject the engagement-levers block** → `backend/agents/prompts.py`, `backend/agents/content_agent.py` → **tcw-backend**
   - In `prompts.py`: add module constant `ENGAGEMENT_LEVERS_BLOCK` (Japanese, qualitative, no numbers),
     placed near `_ANTHROPIC_PLAYBOOK_BLOCK` for locality. Add the `{engagement_block}` placeholder to
     `CONTENT_GENERATION_SYSTEM_PROMPT` and `CONTENT_ADVICE_SYSTEM_PROMPT` (e.g. directly after
     `{playbook_block}`).
   - In `content_agent.py`: pass `engagement_block=ENGAGEMENT_LEVERS_BLOCK` in both `.format()` call sites
     (`process_topic` → generation prompt; `generate_content_advice` → advice prompt). Import the constant.
   - The block is constant (publisher-agnostic) — no helper/gating needed; a plain constant keeps it parallel
     to `playbook_block` while staying always-on.

## Authorized Tier-2 actions
- Edit `backend/agents/prompts.py` and `backend/agents/content_agent.py`.
- Update this spec's `testing.md` checkboxes and write `testresults.md` during Phase 6.
- No git actions, no deletes (those are per-action at Phase 8).

## Deviation log
- 2026-06-22: spec text named the two call sites "process_topic → generation; generate_content_advice →
  advice". Actual code: `generate_article` → `CONTENT_GENERATION_SYSTEM_PROMPT`, `process_topic` →
  `CONTENT_ADVICE_SYSTEM_PROMPT` (no `generate_content_advice` method exists). Intent unchanged — both
  content-prompt `.format()` sites receive `engagement_block=ENGAGEMENT_LEVERS_BLOCK`. Mechanics-only.
