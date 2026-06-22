# Specs — docs-driven development

Every development task in this repo starts with a spec under `docs/specs/<NNN>-<slug>/`
(NNN increments; slug is short kebab-case). The doc set is written BEFORE any code
(harness-engineering Phase 2) and approved as ONE set — that approval is the work's contract.

- **Mandatory files per task** — `requirement.md`, `implementation.md`, `testing.md`,
  `fallback.md`; plus `design.md` whenever the work touches UI/UX. Sections may be short;
  files may not be skipped.
- **Phase-6 output** — `testresults.md` is written during verification (Phase 6), recording the
  run of `testing.md`. It is the OUTPUT of testing, NOT one of the docs approved at the gate.
- **Lifecycle** — `draft` → `approved` (user gate) → `implemented` (flipped at Phase 9) →
  `superseded` (abandoned or replaced; one line on why).
- **Drift rule** — these docs are the *intent map*. Code found contradicting an approved
  `requirement.md` is a bug or an unapproved decision — flag it; never edit the requirement
  to match the code.
- Docs are written in English. Copy the skeletons from `_templates/`.
