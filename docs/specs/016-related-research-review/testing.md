# Testing — Related research review

## Slice 1: Structure

1. Confirm both planned research files exist and the README links to the review.
   - Method: `test -f` and `rg` link check.
2. Confirm the review contains the required research-gap, limitations, future-work, and references
   sections.
   - Method: focused `rg` heading check.

## Slice 2: Evidence and boundaries

1. Confirm no temporary citation token such as `turn25search0` or `cite` remains.
   - Method: `rg -n 'turn[0-9]+|cite' docs/research` with manual inspection of legitimate text.
2. Confirm likes are described as community response rather than article quality and that causal
   language is avoided.
   - Method: focused review of all occurrences of `いいね`, `品質`, `因果`, and `関連`.
3. Confirm the completed model remains hierarchical linear regression with the existing variables;
   new metrics and count models appear only under future work.
   - Method: compare against `qiita-ai-coding-analysis/README.md` and `reports/results.md`.
4. Confirm every substantive numeric platform or prior-study claim has an adjacent source link or
   bibliographic citation.
   - Method: manual citation audit.

## Slice 3: Repository scope

1. Confirm only documentation files in the approved scope changed during implementation.
   - Method: `git diff --stat` and `git diff -- docs/research docs/specs/016-related-research-review`.
2. Confirm no source, dependency, data, or deployment file changed.
   - Method: inspect `git status --short` while separating pre-existing worktree changes.
