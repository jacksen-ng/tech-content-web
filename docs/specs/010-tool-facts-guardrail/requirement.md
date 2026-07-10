# Requirement — tool-facts guardrail (roadmap Phase 0)

- **Status:** implemented <!-- draft | approved | implemented | superseded -->
- **Spec:** 010-tool-facts-guardrail
- **Realizes:** `docs/research-informed-improvement-roadmap.md` → Phase 0 ("Correct the tool-facts guardrail").

## Problem / why now
Generated content states incorrect vendor attributions for in-domain AI-coding tools. A live
example on `gpt-5.4-nano` claimed "Claude Code: OpenAI が提供する" (it is Anthropic's) and
conflated "OpenAI Codex" with GitHub Copilot. In a product whose entire vertical is AI-coding
tools, a wrong vendor attribution is a demo-trust killer.

Root cause (diagnosed against live code): the generate path only grounds when `web_search=True`
(`main_agent.py:379`); even when it grounds, `KnowledgeAgent` judges **availability**, never vendor;
and `gpt-5.4-nano` hallucinates attribution. The app specializes in a small, closed tool set, so
vendor attribution should be locked as authoritative in-context.

This spec was initially a minimal always-on tool table. The research-informed roadmap's Phase 0
review then found the static table needs correcting and hardening before release (a Windsurf
ownership error, a stale Gemini CLI framing, and no source/verification/aliases), and the xhigh
code review found the hard rule over-hedged non-listed tools, could override fresher evidence, and
missed the conversational path. This spec now realizes roadmap Phase 0 and folds in those findings.

## In scope
- A curated, **web-verified** tool-facts table: canonical name → vendor → neutral one-line JA
  definition → **official `source_url`** → **`verified_at` date** → **aliases**.
- **Corrected facts** vs the initial seed: Windsurf vendor → **Cognition**（旧 Codeium）; Gemini CLI
  definition records the **Antigravity CLI** transition rather than presenting it as a current default.
- **Aliases** resolve to a canonical fact (e.g. `OpenAI Codex`→Codex, `Copilot`→GitHub Copilot,
  `Codeium`→Windsurf) so the model is not forced to hedge an already-known product.
- An **always-on** block injected into the article-generation, advice, AND **conversational
  (`MAIN_SYSTEM_PROMPT`)** system prompts — independent of `web_search` / evidence. The block states
  its `verified_at` date so freshness is visible.
- A **hard rule** that: (a) for listed tools the table is the basis, BUT fresher grounded evidence
  wins on conflict; (b) for non-listed tools, state a vendor only when confident, otherwise hedge —
  do not blanket-hedge; (c) never conflate tools.
- A **dependency-free backend test module** covering row well-formedness, critical attributions,
  alias resolution, name-sync with `_guess_tools` (F5 drift guard), and 3-prompt assembly.

## Out of scope
- No UI/UX change — backend prompt change only (no `design.md`).
- No change to the grounding gate / `web_search` behavior — that is roadmap **Phase 1**
  (reconcile always-ground), a separate spec.
- No new runtime dependency (pytest not added; the test module is a plain `__main__` runner).
- No consolidation of `_guess_tools` into a shared source of truth — deferred (a name-sync test
  guards drift meanwhile).
- No model, price, capability, or superiority claims baked into the static definitions.
- No live source-fetching inside the test (sources were web-verified at the gate; see below).

## Impact map (decomposition — from Phase 1.5)
- **Frontend/UX:** n/a. No new UI element or user-facing chrome.
- **Backend/API:** new `backend/agents/tool_facts.py` (data + memoized `build_tool_facts_block()`);
  `{tool_facts_block}` placeholder added to three templates in `agents/prompts.py`
  (`CONTENT_GENERATION_SYSTEM_PROMPT`, `CONTENT_ADVICE_SYSTEM_PROMPT`, `MAIN_SYSTEM_PROMPT`);
  kwarg passed from `agents/content_agent.py` (both entry points) and `agents/main_agent.py` (:524).
  New `backend/tests/test_tool_facts.py` (+ `tests/__init__.py`). No API contract change, no change
  to the grounding gate or the 5-agent wiring. Quality-number red line untouched (factual
  attribution, not a computed metric — renders no number).
- **Data/DB:** n/a. Static in-repo, author-curated + web-verified constant; no crawler/GCS change.
- **Cross-cutting:** no new dependency; within the AI-coding vertical; blast radius = prompt
  assembly only; a wrong row would be worse than today (authoritative-looking error) → every row
  web-verified with a recorded source + date; fast-moving ownership (Windsurf, Cursor, Gemini CLI)
  handled with neutral wording + `verified_at` + the evidence-priority rule.

## Acceptance criteria
1. Every row has non-empty name/vendor/definition, an `https://` `source_url`, and an ISO `verified_at`.
2. Critical attributions correct: Claude Code→Anthropic, Codex→OpenAI, Windsurf→Cognition,
   Devin→Cognition; Gemini CLI definition records the Antigravity transition.
3. Aliases resolve (`OpenAI Codex`→Codex, `Copilot`→GitHub Copilot, `Codeium`→Windsurf).
4. The block is present in all three system prompts with `evidence=None` / `web_search=False`, states
   its `verified_at` date, hedges (not blanket) for non-listed tools, and yields to fresher evidence.
5. `TOOL_FACTS` name set equals what `_guess_tools` recognizes (drift guard).
6. Runtime regeneration on a tool-comparison topic (web_search off) has no wrong attribution.
7. Backend Docker build passes; the test module passes in-container.

## Delegated decisions
- Inject the full table always (not topic-filtered) — trivial token cost.
- Prompt-injection + hard rule only in v1; no post-generation validator (fallback.md future hardening).
- Use `lru_cache` to compute the block once (F6).
- Guard `_guess_tools` drift with a test instead of consolidating now (F5).

## Open questions
<none — facts web-verified 2026-07-10; sources recorded in implementation.md>
