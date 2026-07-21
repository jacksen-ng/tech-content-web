# Testing — Real guided-writing middle steps + reuse-oriented framing

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.
All runtime checks run inside the backend container (`docker compose`), never on the host.

## Slice 1 — Reuse-oriented wording sweep
- [ ] All three popularity strings are gone — verify via
  `docker compose run --rm backend grep -rn "人気" agents/prompts.py agents/article_structure.py`
  returns nothing; `grep -rn "人気" agents/workflow.py` returns only the guardrail line (:63).
- [ ] New wording is valid Japanese and keeps template placeholders intact — verify via manual
  read of the three changed lines (no broken `{publisher_display}` / `{topic}` tokens).
- [ ] Backend still imports and templates format — verify via
  `docker compose run --rm backend python -c "from agents import prompts, article_structure"`.

## Slice 2 — Real existing-content analysis (improve_existing)
- [ ] Two distinctly different pasted articles produce two distinctly different analyses that cite
  the pasted content — verify via `/verify`: drive the improve flow twice in the running app with
  two different drafts, confirm the analysis text differs and references each draft's actual gaps.
- [ ] The analysis names at least one reusable-practice dimension (environment / version /
  verification date / expected-vs-actual / limitations) when the pasted draft omits it — verify
  via the same `/verify` run, manual read of the returned analysis.
- [ ] Provider non-quota error falls back to the static analysis and the flow completes — verify
  via a unit test that injects a raising fake provider into `_suggest_content_analysis` and asserts
  the return equals `analysis_for_existing_content(...)`.
- [ ] Provider **quota** error also falls back to the static analysis (option B) — verify via a
  unit test injecting a quota-error fake provider and asserting `_suggest_content_analysis` returns
  `analysis_for_existing_content(...)` (does NOT raise).

## Slice 3 — Real outline + writing suggestions (generate_new)
- [ ] Two briefs with different `content_type` (troubleshooting vs tutorial) yield structurally
  different outlines — verify via `/verify`: run the new-content flow twice in the app, confirm the
  構成案 heading sets differ meaningfully.
- [ ] The generate_new step issues exactly one LLM call for suggestions+outline — verify via a unit
  test with a counting fake provider asserting `generate_json` called once, `generate` zero times.
- [ ] Provider non-quota error falls back to `support_suggestions` + `outline_from_brief` and the
  flow completes — verify via a unit test with a raising fake provider asserting both static outputs
  are returned.
- [ ] `proposal_payload` still receives the produced outline (draft stage stays wired) — verify via
  the same unit test asserting the returned outline is non-empty and threaded into the payload.

## Cross-cutting
- [ ] No new LLM prompt requests or renders a numeric quality/engagement score — verify via manual
  read of `CONTENT_ANALYSIS_SYSTEM` + `OUTLINE_SUPPORT_SYSTEM` (each carries the no-numbers
  guardrail) and one live run of each flow confirming no score/coefficient text appears.
- [ ] `/code-review` and `/security-review` run clean on the diff (Phase 7).
