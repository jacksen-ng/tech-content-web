# Research-Informed Improvement Roadmap

## Status

Planning document. This roadmap authorizes no code, UI, dependency, deployment, or Git action.
Each implementation phase requires its own approved specification under `docs/specs/` before
work begins.

## Purpose

The application should not optimize for likes or claim that it can measure article quality. Its
purpose is to help an AI-coding practitioner turn a real experience into a technical article that
a reader can understand, assess for applicability, and reuse safely.

This roadmap translates the Qiita engagement analysis, the related-work review, the current
guided-writing workflow, and the tool-facts guardrail review into a phased technical plan.

## Evidence and product position

### What the research supports

- Community response is not article quality. Author reach, article age, and other external
  factors are entangled with a likes count. The application must not render predicted likes,
  engagement scores, or a single quality score.
- After external factors are considered, article structure remains worth examining. The result is
  a qualitative editorial input, not a causal rule such as "more headings produce more likes".
- Reusable technical knowledge needs technical context, reproducible steps, explanations around
  code, version/freshness information, and stated limitations.
- Generative AI is useful for drafting and organizing, but the author must verify factual claims,
  code, and the final publication decision.

### Product statement

> The application helps AI-coding practitioners organize real experience into a technical article
> whose scope, prerequisites, procedure, verification, and limitations are clear to readers.

### Current strengths to preserve

The existing workflow already supports the product statement in important ways:

1. It gathers a structured brief instead of relying on one free-form prompt.
2. It asks the author to confirm an outline before generating a complete Markdown draft.
3. It keeps the author in the editor for manual changes and regeneration.
4. It keeps internal prompts and engagement heuristics out of the user-facing conversation.
5. It does not expose engagement predictions or quality scores.

## Current-state findings

| Surface | Current behavior | Gap or risk | Roadmap response |
| --- | --- | --- | --- |
| Article brief | Captures topic, readers, purpose, tools, problem, solution, and reader outcome. | It does not consistently capture environment, tool/model version, verification date, expected versus actual result, or limits. | Phase 2 |
| Generation workflow | Brief -> outline confirmation -> Markdown -> editor is human-in-the-loop. | The generation prompts still use popularity-oriented wording in places. | Phase 2 |
| Engagement guidance | Internal qualitative guidance asks for structure, focused code, and non-filler depth. | It must remain qualitative and must not become a visible score or causal claim. | Phase 2 guardrail |
| Grounding | The lock-in plan says draft generation should ground facts even when search is not selected. | Live workflow code gathers evidence only when `web_search=True`; this conflicts with the stated lock-in policy. | Phase 1 decision and reconciliation |
| Tool facts | Spec 010 injects a static vendor/name table into article generation and advice prompts. | Static facts can become stale; the table currently has a Windsurf ownership error and lacks aliases, sources, and verification dates. | Phase 0 |
| Final review | The author can edit the Markdown. | There is no explicit non-numeric check for context, reproducibility, freshness, factual support, and limitations. | Phase 3 |
| Research evaluation | The Qiita study analyzes associations with community reaction. | The application has not yet been evaluated for practical reusability or author usefulness. | Phase 4 |

## Design principles

1. **No engagement optimization UI.** Likes are an observational response variable, not a
   quality target or a prediction target.
2. **Context before prose.** Gather the practical conditions before proposing an outline or a
   draft.
3. **Evidence before factual assertion.** Tool ownership, model availability, versions, pricing,
   and release status require an authoritative source or conservative wording.
4. **Explain code, do not merely add code.** A code block needs a purpose, change summary,
   verification guidance, and caveats when relevant.
5. **Human verification remains mandatory.** The application assists drafting; it does not
   certify that a claim, code example, or article is correct.
6. **Keep the vertical narrow.** All work remains limited to AI coding, vibe coding, and harness
   engineering.

## Phased roadmap

### Phase 0 — Correct the tool-facts guardrail

**Goal:** make the existing tool-facts proposal safe enough to implement as a factual guardrail.

**Technical work to specify later**

- Correct the Windsurf ownership row to Cognition/Windsurf.
- Record the Gemini CLI to Antigravity CLI transition rather than presenting Gemini CLI as a
  current default for all readers.
- Extend each fact record with canonical name, aliases, vendor, neutral definition, official
  source URL, and `verified_at` date.
- Add aliases such as `OpenAI Codex` / `Codex` and `Copilot` / `GitHub Copilot`.
- Keep a neutral definition for products whose scope changes frequently; avoid model, price, or
  capability claims in the static table.
- Test every row against its recorded official source and test both article-generation and advice
  prompt assembly.

**Affected surfaces**

- `backend/agents/tool_facts.py`
- `backend/agents/content_agent.py`
- `backend/agents/prompts.py`
- `backend/agents/workflow.py` only if canonical-name matching is deliberately consolidated
- a new focused backend test module

**Exit criteria**

- Every injected fact has an official source and verification date.
- Product aliases resolve to one canonical fact without forcing the model to hedge about an
  already-known product.
- No static fact claims that a product is currently available, newest, cheapest, or superior.

**Implementation gate**

Create a dedicated backend spec before editing runtime code. No dependency is expected.

### Phase 1 — Reconcile factual grounding policy

**Goal:** resolve the mismatch between the grounding plan and the live draft-generation path.

`docs/agent-grounding-style-plan.md` defines draft generation as a grounding case. The current
workflow only calls `_workflow_evidence(...)` when `web_search=True`. This is an intent-versus-code
finding, not a change to make silently.

**Decision required before implementation**

| Option | Behavior | Benefits | Cost and risk |
| --- | --- | --- | --- |
| A. Always ground factual draft claims | Draft mode obtains official/library evidence regardless of the search toggle. | Strongest factual safety and matches the stated plan. | More latency and search cost; must define failure behavior. |
| B. Explicit source-first drafting | The author supplies sources or selects "verify facts" before generation; otherwise the draft uses conservative wording. | Clear author control and predictable cost. | More workflow friction. |
| C. Static facts only | Keep the tool table and preserve optional search for all other facts. | Smallest change. | Does not solve version, release, pricing, or non-listed-tool drift. |

**Recommended direction:** Option A for factual claims in draft mode, with conservative wording
when evidence is unavailable. This is consistent with the existing grounding plan, but it remains
a Tier-1 decision until approved.

**Affected surfaces if approved**

- `backend/agents/main_agent.py`
- `backend/agents/knowledge_agent.py`
- `backend/agents/content_agent.py`
- `backend/agents/prompts.py`
- SSE source handling only if the source-display contract changes

**Exit criteria**

- Factual claims in generated articles either have evidence or are explicitly hedged.
- The explicit `web_search=false` behavior is documented and does not silently contradict the
  approved policy.
- Existing source rendering and availability-confidence rules remain intact.

### Phase 2 — Add a reusable-practice writing workflow

**Goal:** help authors express practical knowledge in a way that readers can assess and reuse.

**Brief fields to propose**

- runtime environment and relevant versions
- AI tool, model, and important configuration
- verification date
- prerequisite knowledge and target reader
- problem symptoms and constraints
- expected result and observed result
- steps tried, final procedure, and validation method
- limitations, failure conditions, and non-applicable cases

**Article templates to propose**

| Article type | Required structure |
| --- | --- |
| Troubleshooting | context -> symptom -> reproduction -> investigation -> solution -> verification -> caveats |
| Tool tutorial | reader and prerequisites -> environment -> task -> procedure -> result -> limitations -> next step |
| Practice report | goal and constraints -> tool setup -> decisions -> implementation -> result -> lessons -> what remains unverified |

**Prompt changes to specify later**

- Replace popularity-oriented copy such as "popular title" and "popular article trends" with
  reader-problem, clarity, applicability, and reuse-oriented wording.
- Ask the generator to explain the intent, change, validation method, and caveat around relevant
  code blocks.
- Preserve the existing rule that engagement knowledge is qualitative, hidden, and non-causal.

**Affected surfaces**

- `frontend/components/` and `frontend/app/` for brief and proposal UI
- `frontend/lib/types.ts`
- `backend/api/schemas/chat.py`
- `backend/agents/workflow.py`
- `backend/agents/prompts.py`
- `backend/agents/content_agent.py`
- `backend/agents/main_agent.py`

**Implementation gate**

This phase changes user-facing workflow and copy. It requires a full spec set including
`design.md`, and explicit approval of the user-visible fields and wording.

### Phase 3 — Add a non-numeric pre-publication review

**Goal:** help the author detect missing practical information without claiming a quality score.

**Candidate checks**

- Is the intended reader and prerequisite environment clear?
- Are tool, model, version, and verification date stated when relevant?
- Can a reader identify the steps and expected result?
- Does each important code block have a purpose and a caveat where needed?
- Are sources attached to factual claims that can drift?
- Are limitations and unverified conditions visible?

**Decision required before implementation**

| Option | Behavior | Benefit | Trade-off |
| --- | --- | --- | --- |
| A. Visible author checklist | The editor shows a manual checklist before publication. | Clear author control; no false precision. | Adds UI surface. |
| B. Assistant review in chat | The assistant returns missing-context questions or revision suggestions. | Reuses the existing conversation flow. | Easier for authors to overlook. |
| C. Both | Checklist summarizes assistant findings. | Strongest workflow support. | Largest UI and state change. |

**Constraint:** do not label the result as a quality, engagement, or performance score. The checks
are prompts for author judgment, not numerical measurements.

### Phase 4 — Evaluate the research contribution

**Goal:** evaluate whether the system helps produce more reusable practical articles.

**Primary evaluation dimensions**

- clarity of reader, environment, and problem context
- reproducibility of the described procedure
- explicitness of validation and limits
- factual traceability and freshness handling
- author control, workload, and perceived usefulness

**Evaluation options**

| Option | Method | Strength | Limitation |
| --- | --- | --- | --- |
| A. Expert or peer review | Review article drafts with a rubric before and after support. | Directly evaluates practical reuse. | Requires reviewers and a rubric. |
| B. Author study | Authors use the workflow and report usefulness, control, and friction. | Feasible for a thesis demo. | Self-report bias. |
| C. Public-post engagement comparison | Compare reactions to manually and system-assisted posts. | Uses the platform outcome. | Strongly confounded by timing, topic, and author reach; not recommended as the primary evaluation. |

**Recommended direction:** combine A and B. Keep public engagement as an exploratory observation,
not evidence that the application caused better outcomes.

### Phase 5 — Maintain the empirical-analysis boundary

**Goal:** preserve the distinction between the Qiita analysis and the application.

- Treat likes as a community-response variable, never a measure of article quality.
- State regression results as associations, not causal effects.
- Keep any engagement-derived guidance qualitative and internal.
- Do not add a visible predicted-likes, engagement-score, or quality-score surface.
- If count-model robustness checks or additional outcome variables are considered, write a
  separate research-analysis plan and obtain advisor approval before changing the fixed baseline.

## Dependency order

1. Phase 0 must complete before the static tool-facts guardrail is released.
2. Phase 1 must be decided before relying on the application for current product facts outside
   the static table.
3. Phase 2 creates the authoring structure required by Phase 3.
4. Phase 4 evaluates Phases 2 and 3; it does not replace the Qiita association analysis.
5. Phase 5 applies throughout all other phases.

## Explicit non-goals

- Predicting or maximizing likes, stocks, page views, or engagement.
- Rendering a numeric quality score.
- Treating author reach as author skill.
- Expanding the product beyond AI coding, vibe coding, and harness engineering.
- Importing code or data from `tech-content-analysis`.
- Automatically publishing an article or certifying generated content as correct.

## Source notes

- Qiita trend context: [Qiita trend announcement](https://corp.qiita.com/releases/2026/04/trend-announcement/).
- Technical context: [Galappaththi, Nadi, and Treude (2022)](https://arxiv.org/abs/2204.00110).
- Code explanation/helpfulness: [Figl et al. (2025)](https://link.springer.com/article/10.1007/s10664-025-10727-w).
- Reproducibility of programming issues: [Mondal et al. (2021)](https://arxiv.org/abs/2111.12204).
- Obsolete technical answers: [Zhang et al. (2019)](https://arxiv.org/abs/1903.12282).
- Vibe-coding verification risks: [Fawzy, Tahir, and Blincoe (2026)](https://kblincoe.github.io/publications/2026_ICSE_SEIP_vibe-coding.pdf).
- Windsurf ownership: [Cognition acquisition announcement](https://cognition.com/blog/windsurf).
- Gemini CLI transition: [Google announcement](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/).

## Next action

Review and approve the roadmap direction. Then create one small implementation spec for Phase 0
only; do not start Phases 1–4 as a combined change.
