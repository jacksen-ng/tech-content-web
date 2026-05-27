# CLAUDE.md

Context guide for Claude Code working in **`tech-content-web`**. Read top-to-bottom for orientation; jump to §9 for hard rules.

---

## 1. What this repo is

`tech-content-web` is a **web-based chatbot application** that helps technical writers produce higher-engagement articles in a deliberately narrow domain. A sibling repository `tech-content-analysis` exists from an earlier analytics + scraping effort; the two are now **independent**. This repo runs its own scraping, analysis, and orchestration backend (see `docs/backend-structure.md`). Overlap with the sibling is accepted for now; any future convergence is a separate decision.

The immediate goal is a **deployable demo** that the author's thesis advisor and seminar juniors can try in a browser. UX polish matters more than feature breadth at this stage. Anything that doesn't serve "professor opens the URL and gets it within 30 seconds" is deferred.

**Current state (as of PR1 + PR2, see `docs/api-chat-plan.md`):** the backend HTTP surface is live locally under `docker compose up`. Routes:
- `GET /health`
- `GET /library/sources` — three publishers (Anthropic / OpenAI / Google) with post counts
- `GET /library/sources/{publisher}/posts` — list of `PostSummary` (no body)
- `GET /library/posts/{source}/{slug}` — `PostDetail` with `body_md`
- `POST /chat/stream` — SSE stream from the agent loop. Request carries `mode: "chat" | "draft" | "explore" | "optimize"`, `web_search: bool`, optional `topic`, optional `user_profile` (level / role / ai_coding_tools / interest_topics), and optional `provider: "gemini" | "azure" | "auto"` (defaults to `settings.LLM_PROVIDER_DEFAULT` = `gemini`). Backend uses these to gate which tools are exposed to the LLM (see §8a) and to drive turn-paced prompt blocks. The frontend always sends `mode="chat"` from a user-typed message; backend reclassifies to `explore` / `optimize` on turn 0 via heuristics (message length, edit keywords, line count). `mode="draft"` is sent only from the propose-confirm flow (see frontend below).

Frontend: the Library page renders real GCS data. The chat workspace has a **single 「送信」** button in the left panel and an inline three-button **LLM provider selector** (Gemini / Azure / 自動切替) above the textarea, defaulting to Gemini. Typing a message starts a dialogue; when the assistant has enough intent (topic + audience + angle, or 3+ turns on a topic) it calls the `propose_article_generation` tool, which surfaces as a confirmation chip below the assistant message: 「完成記事を生成しますか？」 with はい / いいえ buttons. はい streams the full Markdown article into the right column. The right column is an **editable Markdown editor with Edit / Preview tabs** (`OutputEditor` component) — the user can write directly any time, and if they have unsaved edits when accepting a propose chip, an `OverwriteConfirm` modal asks 「上書きしますか？」. First-visit onboarding modal collects an optional `user_profile`; skipping it defaults to intermediate-level tone. When auto-fallback swaps Gemini → Azure mid-turn, the SSE `provider_switch` event surfaces as a small 「Gemini 上限により Azure OpenAI に切替」 label under the assistant bubble. The Navbar is intentionally minimal (logo + 3 nav tabs + settings cog that reopens onboarding) — export / publish / history buttons are deferred until those features exist.

---

## 2. Domain specialization (locked in)

The sibling repo's original scope — "technical content support across all platforms and all topics" — was too broad to defend in a thesis. Cloud, DevOps, LLM research, frontend, infrastructure — each is its own community with its own conventions. Calibrating quality signals across all of them dilutes every claim.

**This repo specializes in one vertical:**

- **AI coding** — using LLMs as coding assistants (Claude Code, Cursor, Copilot, Codex, etc.)
- **Vibe coding** — the Karpathy-popularized practice of building software primarily through natural-language interaction with an AI, accepting generated output without deep line-by-line review
- **Harness engineering** — building scaffolding, eval frameworks, and agent loops around LLMs (a fast-emerging discipline that intersects with the above two)

This is a hard constraint. If a feature request, prompt, or dataset extension drifts outside this vertical, flag it before implementing. Specialization is the thesis defense; widening the scope undermines it.

---

## 3. Target users (informs every UX decision)

| User | What they're checking for | Implication |
|---|---|---|
| Thesis advisor (professor) | Whether the system embodies a defensible research contribution | Demo must surface the *why* — the multi-dimensional quality construct, not just "AI writes article" |
| Seminar juniors / lab members | Whether it's useful for their own writing in the AI coding space | Onboarding must be < 1 minute; output must feel concretely better than ChatGPT-with-no-context |
| The author (self-dogfooding) | Whether it generates content the author would actually publish | Must respect author voice, not flatten it into generic LLM prose |

Implication: **no signup walls, no API key prompts, no "configure your data sources" screens in v1**. The user types a topic, gets useful output. Defaults must be sane.

---

## 4. Data sources (live)

Quality signals and exemplar content come from **five sources** scraped daily by the Cloud Run Job (`crawler`) at 23:00 UTC. Per-source mechanics are in `docs/backend-structure.md` §11b.

| Source | URL | Mechanism | Approx daily volume |
|---|---|---|---|
| Anthropic blog | `anthropic.com/news` + `/engineering` + `/research` | Custom HTML parser (next.js JSON extraction) | ~80 posts |
| Claude Code docs | `code.claude.com/docs/llms.txt` → `.md` twins | `LlmsTxtSource` | ~130 pages |
| OpenAI Codex docs | `developers.openai.com/codex/llms.txt` → `.md` twins | `LlmsTxtSource` | ~80 pages |
| Google Developers blog | `developers.googleblog.com/feeds/posts/default` | `RSSSource` | ~20 posts |
| Google Open Source blog | `opensource.googleblog.com/sitemap.xml` | `SitemapSource` | ~30 posts |

These are treated as **ground-truth exemplars** for what high-signal AI-coding-adjacent technical writing looks like. The analyzer (not yet built) reads from `gs://tech-content-web-raw/raw-blogs/<source>/<scrape-date>/<slug>.json` and produces structural-pattern reports that become Claude-Skills-style knowledge packs for Gemini.

Why these five:
- They publish the most-cited primary sources in the AI coding / vibe coding / harness engineering space
- They have consistent editorial standards (unlike aggregator blogs)
- They're public, robots.txt-permissive, and either ship LLM-friendly `.md` twins or stable RSS / sitemap feeds

**Dropped during scoping**:
- `openai.com/news` — body pages return 403 to all non-browser HTTP clients (Cloudflare); RSS was healthy but body extraction infeasible without headless browser
- `deepmind.google/blog` — coverage was redundant with Google Developers + Google Open Source for AI-coding content

**Out of scope for v1**: Qiita, Zenn, HackerNews, dev.to, OpenAI cookbook, anthropic.com/research (already covered), `/api/` and `/chatgpt/` sections of `developers.openai.com`. Adding any of these requires re-justifying scope vs the thesis specialization in §2.

---

## 5. Thesis context (carried over from the analytics repo)

The web app should not throw away the research framing. The thesis defines "good technical content" as a **multidimensional construct**, and the app should surface this rather than collapse to a single score.

Three axes, all of which the analytics repo has already operationalized:

| Axis | What it measures | How it surfaces in the web app |
|---|---|---|
| **Structural Coherence** | Title length, body length, H2 count, code-to-text ratio z-scored against the AI-coding-corpus baseline | Inline indicators next to draft sections ("this section is 2.1σ longer than typical Anthropic posts") |
| **Audience Fit** | Composite difficulty (kanji ratio / technical-term density / sentence length / code complexity) versus the declared reader level | Difficulty meter that updates as the user types |
| **Performance Prediction** | Embedding-based percentile estimate against high-likes vs low-likes neighbors in the corpus | Shown as "predicted engagement band" with explicit uncertainty disclosure |

**Critical contract**: Performance Prediction is a *prediction*, not a *measurement*, and the article hasn't been published yet. The UI must never claim more certainty than the underlying signal supports. (This is a live thesis tension — see §11.)

**Critical anti-pattern**: do not let LLM-generated critique invent numbers. Every numerical claim in the critique surface must trace back to a computed dataclass produced by this repo's analyzer (e.g. `BlogFeatures` once `backend/analyzer/extractor.py` is built). If a needed metric does not exist yet, raise it as a gap rather than fabricating a plausible-looking value.

---

## 6. Relationship to `tech-content-analysis`

The two repos are **independent**. The sibling repo predates this one and contains an earlier analytics + scraping implementation; this repo no longer depends on it.

```
tech-content-web  (this repo — user-facing demo, self-contained)
├── Chat UI (web app)
├── Conversation orchestration (multi-turn flow, intent capture, skill loading)
├── Backend: scraper / analyzer / skills / search / chat / pipelines
│   └── See docs/backend-structure.md
└── Article draft management

tech-content-analysis  (sibling — independent research codebase)
└── Out of scope for this repo's work
```

**Boundary rule (new)**: do not assume the sibling exposes anything to this repo. Build whatever this repo needs **here**, even if it overlaps with what the sibling already has. Convergence — if ever — is a future decision and must not be assumed by either side mid-build.

---

## 7. App shape (v1)

Minimum viable demo, in order of build priority:

1. **Single-page chat interface** — left: conversation (token-by-token from assistant turns, inline source pills, propose chip when AI is ready to write); right: editable Markdown editor with Edit / Preview tabs. **Done** (`frontend/app/page.tsx` + `IntentColumn` / `OutputColumn` / `OutputEditor`). Both scrollers use `useStickyAutoscroll`. The right column is the canonical draft buffer — users can type into it any time, and assistant-generated articles stream into the same buffer. An `OverwriteConfirm` modal mediates if the user has unsaved edits when AI is about to overwrite.
2. **Intent capture flow** — single 「送信」 button. Backend reclassifies `mode="chat"` to `explore` / `optimize` on turn 0; the system prompt embeds a turn-paced flow plan (1-3 ヒアリング / 4-6 構成案 / 7-10 完成) per `prompts.py::CONVERSATION_FLOW_TEMPLATE`. The assistant calls `propose_article_generation` when intent has converged, which surfaces as a confirmation chip; user confirming sends an internal `mode="draft"` request that forces `generate_article`. `useStageMachine` still tracks the `Gather → Intent → Draft` breadcrumb for the UI signposting in the left panel header.
3. **Draft generation** — produces a full Markdown article, not just an outline. **Done** via the `generate_article` tool (`backend/agents/tools.py`), informed by EvidencePack (KnowledgeAgent) + StyleProfile (StyleAgent) + top-3 related-post structure (`article_structure.build_related_article_context`) + user profile tone block (`profile_prompt.build_tone_block`).
4. **User profile + onboarding** — first visit shows `OnboardingModal` collecting `level` / `role` / `ai_coding_tools` / `interest_topics`. Persisted in `localStorage` (`user_profile_v1`); transmitted on every `ChatRequest.user_profile`. **Skippable** — defaults to intermediate-level tone. Navbar settings icon reopens the modal in edit mode.
5. **Critique panel** — runs the 3-axis quality scorer on the draft and renders findings as inline annotations. **Deferred** — `CriticalAgent` is not built; depends on §11.1.
6. **One-click revise** — applies the critique's prioritized suggestions and regenerates. **Deferred** — waits on #5.

Explicitly out of scope for v1: user accounts, draft history persistence beyond the current session, exporting to Qiita/Zenn, mobile layout, dark mode toggle (pick one and ship it), multi-language UI.

---

## 8. Tech stack (locked)

- **Frontend**: Next.js 16 + React 19 + TypeScript 5 + Tailwind v4. Library page is a client component (avoids docker-compose dual-container SSR URL problem); workspace page streams via `useChatStream`, with `useStickyAutoscroll` pinning both columns to the bottom during streaming unless the user manually scrolls up.
- **Backend (this repo's API layer)**: FastAPI. Mounted under `backend/api/`. Routes split into `health.py` / `library.py` / `chat.py`. Resource clients (GCS, LibraryIndex, AnalysisAgent, SessionStore, MainAgent, KnowledgeAgent) are lazily constructed behind `Depends()` providers in `api/deps.py` so cold starts stay cheap. LLM providers are cached in `agents/providers/__init__.py::_PROVIDER_CACHE` keyed by name; the `auto` provider is built fresh per request because its `_switched` flag is per-conversation state.
- **LLM SDKs**: `google-genai` 1.x **directly** (not langchain) for Gemini, and `openai` 1.40+ for Azure OpenAI — both wrapped behind the `LLMProvider` abstraction in `backend/agents/providers/` so agents above never import either SDK. The sibling repo uses `langchain_google_genai`; this repo intentionally stays leaner — function-calling, streaming, content shaping, and provider translation are done against neutral dataclasses (`Message`, `ToolDecl`, `StepResult`) defined in `agents/providers/base.py`. If a future task is tempted to add langchain, raise it as a scope discussion first.
- **LLM models**: Gemini 2.5 Flash (`GeminiProvider`) is the default for `MainAgent` (dispatcher + streaming) and `ContentAgent` (article generation). GPT-4o on Azure (`AzureOpenAIProvider`) is opt-in via the frontend selector. `KnowledgeAgent` and `analyzer/narrator.py` always use `GeminiProvider` — neither is exposed to provider selection because narrator runs offline (no demo budget protection if Azure-misrouted) and KnowledgeAgent's JSON judgments are cheap and bounded. `narrator.py` overrides the model to `gemini-2.5-flash-lite` for the offline pipeline; everything else uses `gemini-2.5-flash`.
- **Embeddings**: not in use yet. `find_related_posts` does keyword-overlap ranking against LibraryIndex titles in v1 — sufficient for ~360-post corpus. Embedding-based retrieval is deferred until a measured quality complaint comes in.
- **Streaming**: Server-Sent Events. Event envelope is defined in `backend/api/schemas/chat.py` and mirrored in `frontend/lib/types.ts` (`SseEvent`). When `CriticalAgent` lands, a new `critique` event type will be added — **additive only**, never reuse the `finding` slot reserved for it.
- **Persistence**: none in v1. Conversation history lives in process memory (`backend/chat/session_store.py`, 30 min TTL, 10 turn cap). When auth is introduced, the session store gains a `user_id → list[session_id]` index without changing the wire protocol.

Hard avoid for v1: vector DBs (use Claude-Skills-style on-demand loading + Gemini long context — see `docs/backend-structure.md` §6), auth providers, payment integration, observability platforms beyond basic logging.

### 8a. Backend agent surface

Five-agent loop in `backend/agents/` (Main / Content / Analysis / Knowledge / Style), all talking to LLMs through the `LLMProvider` abstraction in `agents/providers/`. Shared dataclasses live in `agents/contracts.py` to avoid circular imports. `CriticalAgent` slot is still reserved (deferred per §7 #5).

**Provider abstraction** (`backend/agents/providers/`):
- `base.py` — `LLMProvider` ABC + neutral dataclasses (`Message`, `TextPart` / `FunctionCallPart` / `FunctionResponsePart`, `ToolDecl`, `ToolParam`, `StepResult`). Three methods: `generate` (non-streaming, returns text + function_calls), `stream` (text-only token iterator), `generate_json` (structured output for KnowledgeAgent).
- `gemini.py` — `GeminiProvider` wrapping `google.genai.Client`.
- `azure_openai.py` — `AzureOpenAIProvider` wrapping `openai.AzureOpenAI`. Lazy-imports `openai` so the Gemini path still works in containers that haven't installed it. Synthesizes stable `tool_call_id`s (`call_{i}_{name}`) for Gemini-originated history that crosses to Azure mid-loop.
- `fallback.py` — `AutoFallbackProvider` composes primary + fallback. On primary 429/503/quota, `generate()`/`generate_json()` swap silently to the fallback; `stream()` cannot raise mid-iteration, so it injects an in-band sentinel chunk `__provider_switch__:azure` (PROVIDER_SWITCH_PREFIX in `errors.py`) which MainAgent intercepts and emits as a `provider_switch` SSE event.
- `schema.py` — `ToolDecl → google.genai.types.FunctionDeclaration` and `ToolDecl → OpenAI JSON-Schema` translators. Nullable params become `nullable=True` for Gemini and `{"type": ["string", "null"]}` for OpenAI.
- `errors.py` — `ProviderSwitch` exception + sentinel helpers.
- `is_quota_error` covers more than literal quotas: 429, 503, "UNAVAILABLE", "high demand" all trigger fallback. Rationale: from the user's perspective, "Gemini briefly unavailable" and "Gemini quota exhausted" both want the same response — swap providers, don't fail the turn.

Agents:
- **`MainAgent`** (`main_agent.py`) — dispatcher. Owns conversation history and the tool loop (max 5 iterations). Resolves the effective conversation mode (`_detect_conversation_mode`) and writes it back to the session. Fires the Grounding Gate (`_should_ground`) when `effective_mode in {"draft", "optimize"}` or when chat / explore matches the JA+EN `_FACT_TRIGGERS` regex. `stream()` takes the per-request `provider` and threads it through the tool executor. Catches `ProviderSwitch` and emits `provider_switch` events; intercepts `PROVIDER_SWITCH_PREFIX` chunks during streaming. **`generate_article` tool short-circuit**: when that tool returns, MainAgent streams the result string directly (via `_chunk_for_stream`) and breaks out of the loop instead of sending the article back into the LLM for a follow-up. Avoids the "GPT-4o returns a one-line summary instead of replaying the article" failure mode and saves one LLM call per draft. Yields `(kind, payload)` tuples — session / token / tool_call / source / propose / provider_switch / error / done.
- **`ContentAgent`** (`content_agent.py`) — article generator. Stateless: no LLM client of its own — `generate_article` and `process_topic` both take `provider: LLMProvider` as an explicit parameter so the per-request provider routes through. Composes prompt with profile → tone → publisher → evidence → style → related-article structure (the top-3 corpus post detail per `article_structure.build_related_article_context`).
- **`AnalysisAgent`** (`analysis_agent.py`) — read-only data service over `reports/<latest>/features.json`. Aggregates `BlogFeatures` rows by publisher. No LLM call. Numbers trace to real fields per §12.4. Acts as the StyleAgent fallback when no sidecar is available.
- **`KnowledgeAgent`** (`knowledge_agent.py`) — fact-layer service. `gather(query, publisher_hint) -> EvidencePack` runs LibraryIndex keyword retrieval + Serper, judges availability via a hybrid JA/EN keyword pre-filter + LLM JSON fallback via `provider.generate_json(schema=_AVAILABILITY_SCHEMA)`. Holds its own `LLMProvider` injected at construction (always `GeminiProvider` via deps; not exposed to per-request selection — see §8 rationale). Powers the Grounding Gate. `has_recent_evidence=True` when any FactItem is within 30 days of JST now (locked policy).
- **`StyleAgent`** (`style_agent.py`) — loads offline-generated `reports/<latest>/style_profiles/{publisher}.json` produced by `analyzer/style_export.py::serialize_style_profile`. Returns `None` when the sidecar is absent (graceful fallback to AnalysisAgent).
- **`CriticalAgent`** — not built. When added it will introduce a `critique` SSE event type (additive).

Tools (provider-neutral `ToolDecl` declarations in `backend/agents/tools.py`):
- `web_search(query)` — Serper (`backend/search/serper.py`). 429 / quota raises `SerperRateLimitError`, absorbed inside the tool — the agent keeps running with local tools.
- `find_related_posts(query, publisher?)` — keyword-overlap ranking over LibraryIndex via `library.search.score_by_title` (shared with KnowledgeAgent).
- `get_publisher_stats(publisher)` — delegates to `AnalysisAgent`.
- `propose_article_generation(topic, outline?, target_audience?, angle?)` — **does not generate**. Side-channel: the executor pushes the payload onto a per-turn `proposes` accumulator and returns a short JA confirmation message to the LLM. MainAgent yields each accumulator entry as a `propose` SSE event after the tool loop; the frontend renders a confirmation chip below the assistant bubble. User confirming the chip triggers an internal `mode="draft"` request which forces `generate_article`.
- `generate_content_advice(topic, publisher?, target_audience?)` — delegates to `ContentAgent.process_topic`. Returns advice-only (3 titles + outline + reader hooks); no full article.
- `generate_article(topic, publisher?, outline?, target_audience?, angle?)` — delegates to `ContentAgent.generate_article`.

Tool gating by effective mode (`main_agent._GEN_TOOLS_BY_MODE`):

| mode | content_advice | propose | generate_article |
|---|---|---|---|
| chat | ✗ | ✗ | ✗ |
| explore | ✓ | ✓ | ✗ |
| optimize | ✓ | ✓ | ✓ |
| draft | ✗ | ✗ | ✓ |

`web_search` is dropped when `ChatRequest.web_search=False`. Turn pacing ("turn ≥ 7 → generate") is enforced inside the system prompt's `CONVERSATION_FLOW_TEMPLATE`, not by tool availability — keeps the tool layer declarative.

API-key rate-limit handling (per `docs/api-chat-plan.md` §3.8, extended for multi-provider):
- LLM quota / 5xx unavailability when `provider in {"gemini", "azure"}` (single-provider mode) → turn terminates with the fixed JP message `APIキーの利用上限に達しました。日付が変わるまでお待ちください。` followed by `done`.
- LLM quota / 5xx when `provider == "auto"` → `AutoFallbackProvider` swaps to the fallback (Azure) on the first failure of the primary (Gemini). MainAgent emits a single `provider_switch` SSE event so the frontend can render the 「Azure に切替」 label. The retry runs against the fallback; if even the fallback hits quota, *then* the turn terminates with the JP message.
- Serper quota → tool call returns a graceful note; agent continues.

---

## 9. Deployment & infrastructure (live)

The demo runs on **Google Cloud Platform**, project `tech-content-web`, region `asia-northeast1` (Tokyo):

- **Compute**: Cloud Run (stateless containers, scale-to-zero, pay-per-request)
- **Database**: **none in v1** — all persistence (raw scrapes, knowledge reports, search cache) lives in **Cloud Storage** as files (see `docs/backend-structure.md` §5). Cloud SQL is reintroduced only if conversation history, user accounts, or other relational state become necessary.
- **LLMs**: Gemini (primary, via API key) and Azure OpenAI (optional fallback, via API key + endpoint). Both stored in **Secret Manager** and injected as env vars at deploy time — never committed, never logged. `AZURE_OPENAI_*` env var naming intentionally matches Microsoft's SDK defaults so future shifts to managed identity / `DefaultAzureCredential` drop in cleanly.

### Currently deployed

| Resource | Name | Notes |
|---|---|---|
| GCS bucket | `tech-content-web-raw` | Holds `raw-blogs/`, future `knowledge-reports/`, `search-cache/` |
| Artifact Registry | `tech-content-web` (Docker repo) | Hosts the `backend` and `frontend` images (the crawler Job reuses the `backend` image) |
| Cloud Run Service | `tech-content-backend` | FastAPI app. Started by overriding `--command=uvicorn --args=api.main:app ...` (Dockerfile CMD stays as the crawler entry). `min-instances=1`, `max-instances=10`, `memory=1Gi`. Reached via two URL aliases — both must be in the CORS allow-list (see CORS gotcha below). |
| Cloud Run Service | `tech-content-frontend` | Next.js app, built with `NEXT_PUBLIC_API_URL` pointing at the backend service URL (looked up at build time via `gcloud run services describe`). `min-instances=1`, `max-instances=10`, `memory=512Mi`. |
| Cloud Run Job | `crawler` | Image-driven; `task-timeout=1800s`, `memory=512Mi`, runtime SA `crawler-runtime`. **Important**: this Job has no `--command` override (see `scripts/bootstrap-gcp.sh` ~L269), so it relies on `Dockerfile CMD = python -m pipelines.crawl_all`. Do not change the Dockerfile default CMD; override it per-deploy-target instead (docker-compose and the backend Service already do). |
| Cloud Scheduler | `crawler-daily` | Cron `0 23 * * *` UTC → POSTs the Job runtime API |
| Secrets | `gemini-api-key`, `serper-api-key`, `azure-openai-key` | Mounted into Job/Service as env vars via `--set-secrets`. `azure-openai-key` is only needed by the Cloud Run Service (chat); the crawler Job does not consume it. |
| CI/CD | GitHub Actions, workflows `deploy-backend.yml` / `deploy-frontend.yml` / `deploy-crawler.yml` | One workflow per Cloud Run target, each gated by its own `paths:` filter so a frontend-only change doesn't rebuild the backend or crawler. Auths via SA JSON key in repo secret `GCP_SA_KEY` (migrate to WIF later). Legacy monolithic `deploy.yml` is kept as a `workflow_dispatch`-only manual fallback. |

**CORS gotcha**: Cloud Run assigns two URL aliases per service — the legacy `*-{hash}-{region-code}.a.run.app` form and the newer `*-{project-number}.{region}.run.app` form. Both must appear in `backend/api/main.py` `allow_origins` because the browser may pick either one. Localhost (`http://localhost:3000`) is included for `docker compose up` dev.

**Workflow path partition** (see `.github/workflows/`):
- `deploy-backend.yml` watches `backend/api/**`, `backend/agents/**`, `backend/chat/**`, `backend/analyzer/**`, `backend/library/**`, `backend/search/**`, `backend/core/**`, `backend/Dockerfile`, `backend/requirements.txt`.
- `deploy-crawler.yml` watches `backend/scraper/**`, `backend/pipelines/**`, `backend/core/**`, `backend/library/**`, `backend/Dockerfile`, `backend/requirements.txt`. Shared paths intentionally trigger both backend and crawler since they share an image.
- `deploy-frontend.yml` watches `frontend/**` only. It looks up the backend URL via `gcloud run services describe` (no longer `needs:`-depends on the backend job) so it can deploy independently.

One-time bootstrap is `scripts/bootstrap-gcp.sh`; full walkthrough in `docs/deployment-gcp.md`.

### Cloud Run constraints Claude Code must respect

- **Stateless containers.** Don't write to local disk expecting persistence — files vanish on the next cold start. Anything durable goes to Cloud SQL, Cloud Storage, or Secret Manager.
- **Listen on `$PORT`.** The container must bind to the port Cloud Run injects via env var, not a hardcoded one.
- **Cold-start sensitivity.** Heavy imports at module top hurt p99. Lazy-init the LLM client, embedding service, and DB pool. For demo windows with the advisor, set `min_instances=1` to keep one warm.
- **Request timeout** defaults to 5 min (max 60). Critique Round 1 + Round 2 must finish inside the configured window — stream early, don't buffer the whole response.
- **Concurrency** defaults to 80 req/instance. Fine for demo; revisit if SSE/WebSocket state explodes.

### Cloud SQL connection pattern

> Reference for when Cloud SQL is reintroduced. v1 does not use it.

- Connect via the **Cloud SQL Python Connector** (`cloud-sql-python-connector`) or Unix socket from Cloud Run — not via public IP with hardcoded credentials.
- **Connection pooling matters more, not less**, because Cloud Run can spin up many container instances and Cloud SQL has a hard connection ceiling. Reuse the sibling repo's `QueuePool(size=10, overflow=20)` pattern; tune `size` down if multi-instance pressure shows up.
- Prefer **IAM auth** over password auth where the connector supports it — fewer secrets to rotate.

### Secrets discipline

- Gemini API key, Azure OpenAI key, Serper key, and any other credentials live in **Secret Manager**, mounted as env vars at Cloud Run deploy time. Env var names: `GEMINI_API_KEY`, `SERPER_API_KEY`, `AZURE_OPENAI_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION`, `AZURE_OPENAI_DEPLOYMENT` (last three can stay non-secret as deploy-time config).
- `.env` files are **local-dev only** and must be in `.gitignore`. See `.env.example` for the full template.
- Never log a full API key, even at DEBUG. If a token must appear in logs, mask all but the last 4 chars.

### Region

Default to **`asia-northeast1` (Tokyo)** — closest to the author and the seminar. Confirm before locking; note that Gemini calls may still route out-of-region depending on model availability, so co-locating the app with users matters more than co-locating with the LLM endpoint.

---

## 10. Coding conventions (carried over from AGENTS.md in the sibling repo)

These are non-negotiable:

- **No inline comments** in generated code. Module-level and function-level docstrings are fine and encouraged. Inline `# this does X` style is forbidden.
- **Propose options before implementing.** For any decision with more than one defensible answer, list 2-3 options with tradeoffs and wait for confirmation. Don't pick silently.
- **Preserve existing architecture.** Don't refactor adjacent code while implementing a feature. If refactoring is needed, propose it as a separate change.
- **Style**: snake_case for Python, camelCase for TypeScript, f-strings (no `.format()` or `%`), 4-space Python indent, 2-space TS indent.
- **Prompts**: any user-facing system prompt stays in Japanese (matches the sibling repo and the target user base). Code identifiers and docstrings stay in English.

**One exception worth flagging**: in the analytics repo's `service/quality/` modules, long module docstrings are intentional (they record threshold derivations for the thesis). If equivalent quality code lands in this repo, preserve that style — the "no comments" rule is about inline comments, not docstrings.

---

## 11. Open decisions (do NOT decide unilaterally)

These are live questions where Claude Code must propose options and wait for direction rather than pick:

1. **Thesis position on Performance Prediction** — still unresolved: case A (drop Performance from the quality definition, keep only as post-hoc validation variable) vs case B (keep as third axis with explicit "prediction not measurement" framing). The UI implications differ — case A means Performance is shown separately as "predicted reception" rather than mixed into a quality score. Don't render the UI assuming one or the other is settled.

2. **Audience Fit target** — currently `UserProfile.level` from the onboarding modal (self-declared). The thesis acknowledges this should eventually be "implied audience extracted from the article's opening." For v1, self-declared via the onboarding flow is fine; flag if implementing the extracted version.

**Resolved since the previous revision** (kept here as a changelog hint):
- Crawling cadence — settled: daily at 23:00 UTC via Cloud Scheduler
- CI/CD pipeline — settled: GitHub Actions with SA JSON key (WIF migration deferred)
- Source list — settled: 5 sources (see §4); OpenAI news and DeepMind explicitly dropped
- API + chat shape — settled in `docs/api-chat-plan.md`: 3 publishers, FastAPI + SSE, in-memory sessions, server-issued session id, Serper quota = degrade / Gemini quota = terminate-turn with fixed JP message
- CriticalAgent — deferred for v1 (decision recorded; layout leaves room for additive re-introduction)
- KnowledgeAgent + Grounding Gate — landed. Fact-sensitive turns and draft / optimize mode trigger `KnowledgeAgent.gather` before the tool loop, inject an evidence block into the system prompt, and emit `source` SSE events with `availability` (`public | preview | restricted | unknown`) + `published_at`. Locked policies: conservative hedged description on no-evidence, 30-day "latest" window, sources collapsed in chat.
- StyleAgent + offline sidecar — landed. `analyzer/style_export.py` writes `reports/<jst-date>/style_profiles/{publisher}.json` from existing aggregator + deep_dive output. `StyleAgent.load()` hydrates at runtime; missing sidecar falls back to `AnalysisAgent.get_publisher_stats`.
- Sibling content-gen flow alignment — landed. `generate_content_advice` tool, related-article structure context (top-3 corpus headings / opening / code-block langs via `agents/article_structure.py`), turn-paced explore/optimize prompt (`CONVERSATION_FLOW_TEMPLATE`), user profile (`profile_prompt.py`, 4 fields: level / role / ai_coding_tools / interest_topics).
- AI-proposed generation — landed. `「生成」` button removed. Single 「送信」 button. Assistant calls `propose_article_generation` when intent has converged; frontend renders a confirmation chip; user confirming sends an internal `mode="draft"` request. `OverwriteConfirm` modal mediates when right column has user edits. Right column is now an editable Markdown editor (Edit / Preview tabs).
- Frontend onboarding — landed. `OnboardingModal` on first visit collects optional `UserProfile`; skippable per §3 demo-readiness; localStorage key `user_profile_v1`; Navbar settings icon reopens for edits.
- Multi-provider LLM abstraction — landed. `backend/agents/providers/` defines `LLMProvider` ABC + neutral `Message`/`ToolDecl`/`StepResult` types; `GeminiProvider` and `AzureOpenAIProvider` translate at the edges; `AutoFallbackProvider` swaps on 429/503/UNAVAILABLE. Frontend has a three-button selector (Gemini default / Azure / 自動切替) and renders `provider_switch` SSE events as a small label under the assistant bubble. KnowledgeAgent and Narrator stay Gemini-only by deliberate omission (per §8 cost / offline-budget rationale). `is_quota_error` deliberately covers 503/UNAVAILABLE in addition to 429 because user intent for auto-fallback is "swap when primary is unavailable," not strictly "swap on quota."
- Draft mode short-circuit — landed. When `generate_article` tool returns, MainAgent streams the result directly via `_chunk_for_stream` and breaks the loop; no follow-up LLM call. Fixes the GPT-4o failure mode where the model would summarize the article instead of replaying it. Also saves one LLM call per draft for both providers.
- FastAPI HTTP surface deployed to Cloud Run — landed. `tech-content-backend` and `tech-content-frontend` Services are live in `asia-northeast1` alongside the existing `crawler` Job. `max-instances=10`, `min-instances=1` for both. The previous "v1 runs locally only" note in §9 no longer applies.
- Deploy workflow split — landed. The monolithic `deploy.yml` was replaced by per-target workflows (`deploy-backend.yml`, `deploy-frontend.yml`, `deploy-crawler.yml`), each gated by its own `paths:` filter so a frontend-only change doesn't redeploy backend or crawler. `deploy-frontend.yml` looks up the backend URL via `gcloud run services describe` instead of depending on the backend job's output. Legacy `deploy.yml` is kept as a `workflow_dispatch`-only manual fallback.
- Backend CORS lockdown — landed. `backend/api/main.py` `allow_origins` is no longer `["*"]`. The allow-list explicitly includes **both** Cloud Run URL aliases for the frontend (`*.a.run.app` and `*-{project-number}.{region}.run.app`) plus `http://localhost:3000`. Forgetting the second alias caused a CORS preflight rejection on first deploy — see the gotcha in §9.

---

## 12. Instructions specifically for Claude Code

When working in this repo:

1. **Treat the domain specialization as a hard constraint.** If a user request implies extending beyond AI coding / vibe coding / harness engineering, surface that drift before implementing. The thesis depends on the narrow scope.

2. **Treat the five data sources in §4 as locked.** Don't propose adding Qiita/Zenn/HackerNews/dev.to or expanding inside Anthropic / OpenAI / Google to extra sections without an explicit scope discussion first. Adding a source means new respectful-crawler review, new GCS folder, new smoke-test coverage.

3. **Demo-readiness is the v1 north star.** When trading off "elegant abstraction" vs "ships sooner and feels good to use," pick the latter. The advisor opens the URL once; first impressions decide a lot.

4. **Never invent quality numbers.** Any numerical critique rendered in the UI must come from a computed dataclass produced by this repo's `analyzer/` module (e.g. `BlogFeatures` in `analyzer/extractor.py`). If a needed metric doesn't exist yet, raise that as a gap rather than fabricating a plausible-looking value. **Single carve-out**: `FactItem.availability` is LLM-judged, not derived from BlogFeatures — and must therefore always be rendered with its `availability_confidence` and `source_url` (in the prompt's evidence block and the frontend pill alike). Don't extend this carve-out to other fields without an explicit scope discussion.

5. **Respect open decisions in §11.** For any of those, propose options (typically 2-3) with tradeoffs and wait. Don't pick silently in the interest of "moving forward."

6. **Treat the sibling repo as out of scope.** Do not import from it, do not call into it, do not assume it exposes anything to this repo. If a feature needs scoring, scraping, or baselines, build them **here** (see `docs/backend-structure.md`). Overlap with the sibling is accepted.

7. **No inline comments. Multiple options before implementing. Preserve existing architecture.** (AGENTS.md, repeated because it gets violated most often.)

When in doubt, ask. The thesis decisions and the boundary between this repo and the sibling repo are the two areas where wrong calls compound fastest.