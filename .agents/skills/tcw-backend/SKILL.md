---
name: tcw-backend
description: Backend domain context for tech-content-web. Load when working on FastAPI routes, the 5-agent loop (Main/Content/Analysis/Knowledge/Style), the LLM provider abstraction (Gemini/OpenAI/auto-fallback), tool declarations and gating, the grounding gate, sessions, or anything under backend/agents, backend/api, backend/chat, backend/search. Covers the agent surface, tool gating by mode, and provider rules.
---

# tcw-backend

## Authentication migration preparation (spec 042)

`api/auth.py` selects one verifier by `AUTH_MODE`; new mode uses `api/better_auth.py` and requires both the server bridge secret and ES256 JWT with fixed issuer/audience and a maximum 60-second lifetime. `AUTH_ADMISSIONS_PAUSED` is independent. `api/routes/chat.py` verifies ownership before quota and agent construction. `chat/session_store.py` stores owner-bound `chat:v2:` records with atomic owner-conditional read/TTL/save; unknown IDs receive fresh server IDs and old ownerless keys are unread. Whole-document writes from the same owner still have the previous concurrency limitation. Production cutover completed on 2026-09-23 (spec 043); a status-restricted rollback remains unrehearsed; see specs 042/043 evidence.

> **Snapshot — verify before trusting.** Paths/symbols below are point-in-time. Per harness-engineering Phase 3.5, Read/Grep the live file before editing or citing it; if it has drifted, the code wins — update this skill.
> **Ground-truth anchors:** routes `backend/api/routes/{health,chat,library}.py` · wiring `backend/api/main.py` (app + CORS) · DI `backend/api/deps.py` · schemas `backend/api/schemas/{chat,library}.py` · agents `backend/agents/{main_agent,content_agent,analysis_agent,knowledge_agent,style_agent}.py` + `contracts.py`,`tools.py`,`prompts.py`,`profile_prompt.py`,`article_structure.py`,`tool_facts.py` (spec 010 tool-facts guardrail; tests `backend/tests/test_tool_facts.py`) · providers `backend/agents/providers/{base,gemini,openai_provider,fallback,schema,errors}.py` · sessions `backend/chat/session_store.py` · search/library `backend/search/serper.py`,`backend/library/{index,search,publishers}.py`.

## HTTP surface (FastAPI, under `backend/api/`)
Routes live in `backend/api/routes/` (`health.py` / `chat.py` / `library.py`); request/response schemas in `backend/api/schemas/` (`chat.py` / `library.py`):
- `GET /health`
- `GET /library/sources` — three publishers (Anthropic / OpenAI / Google) with post counts
- `GET /library/sources/{publisher}/posts` — `PostSummary` list (no body)
- `GET /library/posts/{source}/{slug}` — `PostDetail` with `body_md`
- `POST /chat/stream` — SSE from the agent loop. Request: `mode: chat|draft|explore|optimize`, `web_search: bool`, optional `topic`, optional `user_profile`, optional `provider: gemini|openai|auto` (default `settings.LLM_PROVIDER_DEFAULT` = openai).

Resource clients (object store, LibraryIndex, AnalysisAgent, SessionStore, MainAgent, KnowledgeAgent) are lazily constructed behind `Depends()` in `api/deps.py` so cold starts stay cheap. Provider cache lives in `agents/providers/__init__.py::_PROVIDER_CACHE` keyed by name; the `auto` provider is built fresh per request (its `_switched` flag is per-conversation state).

## Provider abstraction (`backend/agents/providers/`)
Agents never import an LLM SDK directly — everything goes through `LLMProvider`.
- `base.py` — `LLMProvider` ABC + neutral dataclasses (`Message`, `TextPart`/`FunctionCallPart`/`FunctionResponsePart`, `ToolDecl`, `ToolParam`, `StepResult`). Three methods: `generate` (non-stream, text + function_calls), `stream` (text-only iterator), `generate_json` (structured output).
- `gemini.py` — wraps `google.genai.Client`. **Do not add langchain** (sibling repo uses it; this repo stays leaner — raise as scope discussion if tempted).
- `openai_provider.py` — wraps `openai.OpenAI` (official, not Azure), lazy-imports `openai`; model via `settings.OPENAI_MODEL` (default `gpt-6-luna`, spec 045). Synthesizes stable `tool_call_id`s (`call_{i}_{name}`) for Gemini-originated history crossing to OpenAI mid-loop (the auto-fallback path).
- `fallback.py` — `AutoFallbackProvider` (gemini primary + openai fallback). On primary 429/503/quota, generate/generate_json swap silently; `stream()` cannot raise mid-iteration so it injects sentinel `__provider_switch__:openai` (PROVIDER_SWITCH_PREFIX in `errors.py`), which MainAgent turns into a `provider_switch` SSE event.
- `schema.py` — `ToolDecl` → Gemini FunctionDeclaration / OpenAI JSON-Schema. Nullable: `nullable=True` (Gemini) vs `{"type": ["string","null"]}` (OpenAI).
- `errors.py` — `ProviderSwitch` + sentinel helpers. `is_quota_error` covers 429, 503, "UNAVAILABLE", "high demand" — user intent is "swap when primary unavailable," not strictly "on quota."

## Models
OpenAI `gpt-6-luna` (provider `openai`, model via `OPENAI_MODEL`, spec 045) is the default for MainAgent + ContentAgent; the frontend selector exposes `OpenAI GPT-6 Luna` and `Claude Sonnet 5.5` (`claude-sonnet-5-5`, via `ANTHROPIC_MODEL`) with provider brand icons. KnowledgeAgent also runs on the OpenAI provider (wired in `api/deps.py`). `analyzer/narrator.py` remains **Gemini-only by deliberate omission** — it runs offline at report-build time (not the chat hot path) and degrades gracefully without a key; it overrides to `gemini-2.5-flash-lite`. `GeminiProvider` stays in the tree for the narrator and the dormant `auto` path (gemini primary + openai fallback). (Slice 2, deferred: rewire narrator + crawler off Gemini.)

## The 5 agents (`backend/agents/`)
Shared dataclasses in `agents/contracts.py`. `CriticalAgent` slot reserved (deferred).
- **MainAgent** (`main_agent.py`) — dispatcher. Owns history + tool loop (max 5 iters). Resolves effective mode (`_detect_conversation_mode`), writes it back to session. Grounding Gate (`_should_ground`) fires when effective_mode in {draft, optimize} or chat/explore matches the JA+EN `_FACT_TRIGGERS` regex. Draft/optimize always ground regardless of `web_search`; the guided-writing workflow draft path (`_stream_workflow` → `_workflow_evidence`) also grounds unconditionally (spec 011). `web_search=false` means **corpus-only** — live web (Serper) is gated `_SERPER_MAX_RESULTS if web_search else 0` on both the chat and workflow paths. Catches `ProviderSwitch`, intercepts PROVIDER_SWITCH_PREFIX chunks. **generate_article short-circuit**: when that tool returns, MainAgent streams the result directly via `_chunk_for_stream` and breaks the loop — no follow-up LLM call (fixes GPT-4o summarizing instead of replaying; saves one call/draft). Yields `(kind, payload)`: session/token/tool_call/source/propose/provider_switch/error/done.
- **ContentAgent** (`content_agent.py`) — article generator, **stateless**: `generate_article` and `process_topic` both take `provider: LLMProvider` explicitly. Prompt = profile → tone → publisher → evidence → **tool_facts** (always-on authoritative tool→vendor block, `tool_facts.build_tool_facts_block()`, spec 010) → style → playbook → engagement → related-article structure (top-3 corpus detail via `article_structure.build_related_article_context`).
- **AnalysisAgent** (`analysis_agent.py`) — read-only over `reports/<latest>/features.json`. Aggregates `BlogFeatures` by publisher. No LLM. Acts as StyleAgent fallback.
- **KnowledgeAgent** (`knowledge_agent.py`) — `gather(query, publisher_hint, max_corpus=5, max_serper=5) -> EvidencePack`: LibraryIndex keyword retrieval + Serper (skipped when `max_serper=0`; callers pass `web_search`-gated limit — spec 011), availability judged by JA/EN keyword pre-filter + LLM `generate_json(schema=_AVAILABILITY_SCHEMA)`. Holds its own provider instance (the OpenAI provider, wired in `api/deps.py`; not per-request selectable). `has_recent_evidence=True` when any FactItem within 30 days of JST now (locked).
- **StyleAgent** (`style_agent.py`) — loads `reports/<latest>/style_profiles/{publisher}.json`. Returns `None` when absent (falls back to AnalysisAgent).

## Tools (`backend/agents/tools.py`, neutral `ToolDecl`)
`web_search(query)` (Serper; 429 raises SerperRateLimitError absorbed in-tool) · `find_related_posts(query, publisher?)` (keyword overlap via `library.search.score_by_title`) · `get_publisher_stats(publisher)` · `propose_article_generation(...)` (**does not generate** — pushes payload to per-turn `proposes` accumulator, returns short JA confirm; MainAgent yields each as a `propose` event) · `generate_content_advice(...)` (advice only: 3 titles + outline + hooks) · `generate_article(...)` (delegates to ContentAgent).

## Tool gating by effective mode (`_GEN_TOOLS_BY_MODE`)
| mode | content_advice | propose | generate_article |
|---|---|---|---|
| chat | ✗ | ✗ | ✗ |
| explore | ✓ | ✓ | ✗ |
| optimize | ✓ | ✓ | ✓ |
| draft | ✗ | ✗ | ✓ |
`web_search` dropped when `web_search=False`. Turn pacing ("turn ≥ 7 → generate") lives in the system prompt's `CONVERSATION_FLOW_TEMPLATE`, not in tool availability — keeps the tool layer declarative.

## Rate-limit handling
- Single-provider (gemini|openai) quota/5xx → turn terminates with fixed JP message `APIキーの利用上限に達しました。日付が変わるまでお待ちください。` then `done`.
- `auto` → AutoFallbackProvider swaps to OpenAI on first Gemini failure, emit one `provider_switch` event; if OpenAI also hits quota, terminate with the JP message.
- Serper quota → graceful note, agent continues.

## Conventions
snake_case, 4-space, f-strings only, no inline comments (docstrings encouraged). Preserve architecture; propose refactors separately. System prompts stay Japanese; code/docstrings English. Never invent quality numbers (see tcw-data-knowledge). Persistence is in-memory only (`chat/session_store.py`, 30-min TTL, 10-turn cap).
