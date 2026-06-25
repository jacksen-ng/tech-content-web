# Testing — backend engagement levers in content prompts

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — inject the engagement-levers block
- [x] `ENGAGEMENT_LEVERS_BLOCK` is defined and `{engagement_block}` appears in both content prompts —
      verify via `grep -n "ENGAGEMENT_LEVERS_BLOCK\|{engagement_block}" backend/agents/prompts.py`.
- [x] Both prompts render without `KeyError` and contain the block — verify via a `docker run --rm -i`
      Python script (heredoc) that imports `prompts` and `format_map`s both prompts; assert each prompt's
      field set matches the kwargs `content_agent` passes (run in container per the no-host-pip rule).
- [x] The block contains **no digits and no causal phrasing** — verify via `re.search(r"[0-9]", BLK)`
      in the docker run (returns none) plus a manual read for causal phrasing.
- [x] Block is Japanese and complements (does not contradict) the publisher/playbook guidance — verify via manual read.
- [ ] End-to-end: run the app, drive a draft generation, confirm the article reads naturally and surfaces
      no study numbers — verify via `/run` + manual inspection of the streamed draft. **DEFERRED — see testresults.md.**
