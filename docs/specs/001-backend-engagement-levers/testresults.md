# Test results — backend engagement levers (Phase 6)

Run date: 2026-06-22. Slice 1 only (the whole spec is one slice).

| # | Criterion | Method | Result | Evidence |
|---|---|---|---|---|
| 1 | Constant + `{engagement_block}` present in both prompts | `grep -nE` on `prompts.py` | **PASS** | def at line 191; placeholder at lines 133 (GEN) + 204 (ADV) |
| 2 | Both prompts render, no `KeyError`, block injected | `docker run --rm -i python:3.12-slim` rendering both templates via `format_map` | **PASS** | GEN field set (12) == `generate_article` kwargs; ADV field set (8) == `process_topic` kwargs; `編集方針として意識する` present in both renders |
| 3 | No numeric / causal phrasing in the block | `re.search(r"[0-9]", BLK)` in the docker run + manual read | **PASS** | regex match = none; block hedges with `反応を保証するものではありません` (associational, not causal) |
| 4 | Block is Japanese and complements publisher/playbook | manual read | **PASS** | code lever framed as "purposeful, not filler" (`コードの分量そのものは記事の魅力にはなりません`) — compatible with the publisher avg-code-block hint |
| 5 | E2E: draft reads naturally, no study numbers surface | `/run` + manual | **DEFERRED** | pure prompt-string change; rendering proven mechanically (1–4). "Reads naturally" is a human/demo judgment — to be confirmed by the user at demo time. No number can leak from a digit-free block. |

## Notes
- First two docker attempts ran WITHOUT `-i`, so stdin (the heredoc script) never reached the
  container — `python -` executed an empty program (exit 0, no output). Re-run with `-i` is the
  valid one. Lesson candidate (Phase 9): `docker run` needs `-i` to consume a heredoc script.
- Gate (Phase 7) `/code-review` + `/security-review` deferred to run once over the full diff
  (backend + frontend) before the Phase-8 git approval.
