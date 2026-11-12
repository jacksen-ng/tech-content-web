# Testing — Study 3 template reader pages

- **Status:** implemented (2026-11-12, 699218a)
- **Spec:** 051-study3-template-reader-pages

Rows are PASS or FAIL only after the method ran (L-006); each method names the failure it catches (L-016).

## Slice 1
- [ ] **T1 — pipeline fidelity.** `run.log` shows the three stages with `workflow=generate_new`,
  model `gpt-6-luna`, and the brief's practice fields equal `briefs.md` byte for byte. Catches: a
  hand-built prompt or a dropped author field.
- [ ] **T2 — no fabrication.** Manual read of each article against its brief and evidence sources:
  every version, command result and verification claim appears in the brief or a listed source.
  Catches: invented results.
- [ ] **T3 — length and shape.** Body 500-750 characters excluding whitespace and Markdown, at most
  three `##` sections plus a closing. Catches: concise mode not applied.

## Slice 2
- [ ] **T4 — content fidelity.** `check_pages.py` on 13-15 (H1, every heading and list item, no
  extra text). Catches: wrong mapping or leftover text.
- [ ] **T5 — no method hint and layout.** grep for 「システム」「GPT」「テンプレート」「条件」; scrollWidth
  check at 390 px. Catches: a revealing label; phone overflow.
- [ ] **T6 — build.** Frontend `npm run build` in the container passes.
- [ ] **T7 — production.** After push: 13-15 return 200 and match committed sha256; 1-12 return
  404; `/`, `/research`, `/slide`, `/library` return 200. Catches: a deploy that missed the files or
  broke public pages.

## Slice 3
- [ ] **T8 — form completeness.** `form_ja.md` lists the URL of each article and every heading that
  appears in that article. Catches: questions that name a section the article does not have.
