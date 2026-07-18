# Testing — Qiita variance-decomposition chart

Phase 6 runs this file top to bottom. A criterion without a verification method is not a criterion.

## Slice 1 — Reproducible chart

- [ ] The Python script reads `reports/phase3_results.json` and writes the new PNG path — verify
  by running it in the documented Docker environment and checking the process exit status.
- [ ] Displayed values are 20.7%, 7.1%, and 72.2%, summing to 100.0% — verify by parsing the JSON
  and checking the script's rounded values with a focused Python assertion in Docker.
- [ ] The output is a valid non-empty PNG with a readable single stacked bar and all three labels —
  verify by opening the local PNG for visual inspection.
- [ ] Existing Phase 3 JSON and existing figure files remain unchanged — verify with file hashes
  captured before and after the script run.
