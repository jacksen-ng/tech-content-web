# Test Results — Qiita variance-decomposition chart

- **Status:** passed
- **Date:** 2026-07-18

## Slice 1 — Reproducible chart

- [x] The Python script reads the Phase 3 JSON and writes the PNG — passed by running the script
  in a disposable Docker `python:3.12-slim` container after installing the existing pinned
  requirements. The output path is `reports/figures/fig_variance_decomposition.png`.
- [x] Displayed values are 20.7%, 7.1%, and 72.2%, summing to 100.0% — passed by a container
  assertion against `phase3_results.json`.
- [x] The output is a valid non-empty PNG with a readable single stacked bar and all three labels
  — passed by PNG-signature assertion, `file` validation (2520 × 1260 RGBA PNG), and visual
  inspection after directly applying a read-only Japanese system font.
- [x] Existing Phase 3 JSON and existing figure files remain unchanged — passed by matching
  before/after SHA-1 values for the JSON and all three pre-existing figure files.

## Notes

Docker was initially unavailable, and the package-default Japanese font rendered as missing
glyphs. Both issues were resolved before the final successful verification.
