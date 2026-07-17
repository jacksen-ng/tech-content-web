# Test Results — Record the settled research-presentation rule

- **Spec:** 028-research-presentation-rule
- **Run date:** 2026-07-17
- **Result:** all scoped criteria passed

## Per criterion

| Criterion | Method | Result | Evidence |
| --- | --- | --- | --- |
| Exact title | Focused `rg` on `AGENTS.md` | pass | The exact title appears once in the settled presentation paragraph |
| Strict eight-page rule | Focused text inspection | pass | Rule says exactly 8 pages/slides including the title page and to compress instead of adding slides |
| Prompt not stored | `find docs/research` plus focused inspection | pass | No presentation-prompt file exists; only the concise AGENTS rule and harness spec are stored |
| Existing AGENTS structure | `rg` for routing, domain, approval, and open-decision headings | pass | All four load-bearing headings remain present |
| Scope and safety | Manual review | pass | No secret, dependency, runtime, deployment, UI, backend, data, or numeric-quality change |

## Quality and security gates

The project-preferred `/code-review` and `/security-review` gates are not callable in the current
tool surface. Per L-004, they are recorded as unavailable rather than passed. Focused documentation
inspection was used as the local fallback.

## Failures & follow-up

None.
