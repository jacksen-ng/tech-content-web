# Plan — Library API + Chat API (FastAPI + Gemini)

> **Historical plan — infrastructure sections are superseded.** This document records
> the plan as written before implementation; it is kept as a record of the API design
> decisions, which still hold. Its *infrastructure* assumptions do not: the app no longer
> runs on GCP (spec 035 moved it to Vercel + Cloudflare R2 + Upstash Redis, spec 036
> removed the residue), so references below to Cloud Run, the `crawler` Cloud Run Job,
> `scripts/bootstrap-gcp.sh`, and GCS describe a platform that no longer exists. The daily
> crawl now runs as `/cron/crawl` under Vercel Cron, and the corpus lives in R2 reached
> through `backend/core/object_store.py`. For the current shape see the `tcw-cloud-infra`
> skill, not this file.

Status: all decisions resolved (see §7). Pending final approval to start
coding. PR 1 (Library) lands first; PR 2 (Chat) follows.

Scope of this plan: stand up the backend HTTP surface for `tech-content-web`
so the frontend can (1) populate the Library page from the GCS-scraped
corpus and (2) drive the existing chat column with a Gemini-backed
multi-agent loop. Both backend and frontend changes are in scope.

Out of scope for this plan (deferred to later PRs):
- **CriticalAgent / critique panel** — confirmed by the user to be deferred
  for v1. The agent interface and SSE shape are designed so it can be
  slotted in later without breaking changes (see §3.4, §3.3).
- Article persistence beyond the current chat session.
- Authentication, accounts, rate limiting.
- Cloud Run deployment of the new API. This plan ends at "runs locally via
  docker-compose and is ready to be deployed."

The sibling repo `tech-content-analytics` is **referenced for design only**.
Per `CLAUDE.md` §6, no module from it will be imported. Equivalent code is
re-built in this repo where needed (Serper client, agent loop, prompts).

---

## 0. What lands in the repo when this is done

```
backend/
├── api/                              NEW
│   ├── __init__.py
│   ├── main.py                       FastAPI app factory, CORS, route mounting
│   ├── deps.py                       lazy LLM / GCS / library-index providers
│   ├── routes/
│   │   ├── health.py                 GET /health
│   │   ├── library.py                library endpoints (§2)
│   │   └── chat.py                   POST /chat/stream  (SSE)
│   └── schemas/
│       ├── library.py                Pydantic: PublisherSummary, PostSummary, PostDetail
│       └── chat.py                   Pydantic: ChatRequest + SSE event models
├── library/                          NEW (read-only view over raw-blogs/)
│   ├── __init__.py
│   ├── index.py                      LibraryIndex: in-memory cache + TTL refresh
│   └── publishers.py                 source-slug → publisher rollup mapping
├── agents/                           NEW (re-built; not shared with sibling)
│   ├── __init__.py
│   ├── main_agent.py                 dispatcher + tool loop, streams tokens
│   ├── content_agent.py              article + outline generation
│   ├── analysis_agent.py             reads analyzer reports / library stats
│   ├── prompts.py                    Japanese system prompts (module constants)
│   └── tools.py                      Gemini function-calling tool defs + handlers
├── search/                           NEW
│   ├── __init__.py
│   └── serper.py                     thin Serper wrapper (re-built from sibling)
├── chat/                             NEW
│   ├── __init__.py
│   └── session_store.py              in-memory session_id → messages, 30 min TTL
└── (existing) core/, scraper/, analyzer/, pipelines/   UNCHANGED

frontend/
├── lib/
│   ├── api.ts                        EDIT: add library fetchers, keep chat()
│   ├── types.ts                      EDIT: add Publisher/Post types, refine SseEvent
│   └── sse.ts                        UNCHANGED
├── hooks/
│   └── useChatStream.ts              EDIT: drop finding, add source, capture session
├── components/library/
│   ├── SourceColumn.tsx              EDIT: render real posts (list of PostCard)
│   ├── PostCard.tsx                  NEW
│   └── EmptySourceCard.tsx           kept as loading/zero-data fallback
├── components/output/
│   └── DraftPreview.tsx              EDIT: append a SourcesList under the markdown
├── components/output/
│   └── SourcesList.tsx               NEW (simple citation list)
├── app/library/page.tsx              EDIT: fetch library data, pass to columns
└── app/page.tsx                      UNCHANGED (already wires useChatStream)

docker-compose.yml                    EDIT: drop pgvector db service (v1 has no DB);
                                      backend service overrides CMD with an explicit
                                      `command:` to run uvicorn for local dev.
backend/Dockerfile                    UNCHANGED. The Cloud Run Job `crawler`
                                      (created in scripts/bootstrap-gcp.sh) does
                                      not pass --command, so it relies on
                                      Dockerfile CMD = `python -m pipelines.crawl_all`
                                      to keep the daily scraper alive. Local dev
                                      and the future API Cloud Run Service both
                                      override CMD instead of changing it here.
backend/requirements.txt              UNCHANGED (fastapi / google-genai / httpx
                                      already present)
.env.example                          EDIT: add NEXT_PUBLIC_API_URL hint
```

---

## 1. Publisher rollup (the 3 "companies")

The user requirement says "3 companies". This maps cleanly onto the
publisher rollup already documented in `CLAUDE.md` §4 and used by the
analyzer report:

| Publisher key | Display name (UI, JP) | GCS source folders                  |
|---------------|-----------------------|-------------------------------------|
| `anthropic`   | Anthropic             | `anthropic`, `claude-docs`          |
| `openai`      | OpenAI                | `openai-codex`                      |
| `google`      | Google                | `google-developers`, `google-opensource` |

This mapping lives in `backend/library/publishers.py` as the single source
of truth. The analyzer reports already use the same rollup, so any future
cross-references stay consistent.

---

## 2. Backend — Library API

### 2.1 Endpoints

```
GET  /health
GET  /library/sources
        → 200: { publishers: [ PublisherSummary, ... ] }
GET  /library/sources/{publisher}/posts?limit=50&offset=0
        → 200: { publisher: "anthropic", total: 226, posts: [ PostSummary, ... ] }
        → 404 if publisher key unknown
GET  /library/posts/{publisher}/{slug}      (optional — see §2.4)
        → 200: PostDetail   (full body_md)
        → 404 if not found
```

### 2.2 Schemas (Pydantic)

```python
class PublisherSummary(BaseModel):
    key: str                  # "anthropic" | "openai" | "google"
    display_name: str
    post_count: int
    latest_scraped_at: datetime | None

class PostSummary(BaseModel):
    publisher: str            # publisher key
    source: str               # underlying GCS folder, e.g. "claude-docs"
    slug: str
    title: str
    url: str
    published_at: datetime | None
    scraped_at: datetime

class PostDetail(PostSummary):
    body_md: str
```

`PostSummary` is what the Library UI renders. Body is loaded lazily via
`/library/posts/...` so the list endpoint stays small.

### 2.3 LibraryIndex (in-memory cache)

Going to GCS on every request would burn cold starts and cost. Design:

- A single `LibraryIndex` singleton in `backend/library/index.py`.
- `ensure_loaded()` lazy-loads on first request after process boot.
- Holds `dict[publisher_key, list[PostSummary]]` sorted by `scraped_at` desc.
- TTL of 5 minutes; on the next request after expiry, the index re-reads
  from GCS before serving. No background scheduler thread in v1.
- 360 posts × ~1KB of metadata ≈ a few hundred KB resident — fine.

Loading is **metadata-only**: each blob's JSON is read to extract
`title`, `url`, `published_at`, `scraped_at`, `slug`, `source`. `body_md`
is **not** held in memory; it is fetched only when `/library/posts/...`
is hit. This keeps cold start fast.

Refresh uses `ThreadPoolExecutor(max_workers=16)` so the first load takes
~1–2s instead of ~10s sequentially.

**Options considered:**

- **A (chosen)** — lazy load + 5-minute TTL, metadata-only cache.
- B — eager load at app startup. Rejected: hurts Cloud Run cold start on
  every scale-from-zero; the API is the user-facing path.
- C — no cache, GCS per request. Rejected: each Library page view would
  trigger ~360 blob downloads; unacceptable latency.

### 2.4 Decision to defer (`/library/posts/{publisher}/{slug}`)

This endpoint is **implemented in PR 1 but not wired into the UI**. The
Library page only needs lists in v1. The endpoint is included because
(a) building it is cheap once the index exists, and (b) the chat agent's
`find_related_posts` tool will reuse the lookup path. **Open decision —
see §7.3.**

---

## 3. Backend — Chat API

### 3.1 Endpoint

```
POST /chat/stream
  request body: ChatRequest
  response:    text/event-stream  (SSE)
```

Single endpoint, streaming only. The frontend already consumes SSE via
`useChatStream`, so a non-streaming alternative is not needed.

### 3.2 Request schema

```python
class ChatRequest(BaseModel):
    session_id: str | None = None       # client may omit; server returns one
    message: str                        # 1..5000 chars
    publisher: Literal["anthropic", "openai", "google"] | None = None
    topic: str | None = None
    web_search: bool = True
```

Why these fields and not the sibling's full surface:

- `platform` in sibling is Qiita/Zenn/HackerNews — irrelevant here. We
  replace it with `publisher`, which the user can optionally pin so the
  agent biases toward that publisher's voice. Default `None` = no bias.
- `user_profile` is dropped for v1 — `CLAUDE.md` §3 forbids signup walls;
  no reader level collected on first contact. The agent infers tone.
- `draft_id` / persistence fields are dropped — no DB in v1.

### 3.3 SSE envelope

Lines are `data: <json>\n\n`. Event shapes (kept in sync with
`frontend/lib/types.ts`):

```ts
type SseEvent =
  | { type: "session"; session_id: string }       // first event, always
  | { type: "token";   text: string }             // streamed model output
  | { type: "tool_call"; name: string; args: unknown }
  | { type: "source"; title: string; url: string; publisher: string }
  | { type: "error"; message: string }
  | { type: "done" }
```

Differences vs the existing frontend types:

- `finding` is **removed for this PR** — depended on `CLAUDE.md` §11.1
  (Performance Prediction position) and on CriticalAgent. Both are
  deferred. When critique returns, a new event type
  `{ type: "critique"; ... }` can be added without touching existing
  events — additive, no breaking change.
- `session` is **added** so the client can keep using the same session
  for follow-up turns without external state.
- `source` is **added** to surface Serper / library hits in the right
  column as citations under the streamed article.

### 3.4 Agent loop (re-built; not imported from sibling)

The user has confirmed the v1 lineup is **two LLM agents** plus one
deterministic data service. CriticalAgent is deferred:

| Agent             | Role                                                                                              | Calls LLM?      |
|-------------------|---------------------------------------------------------------------------------------------------|-----------------|
| **MainAgent**     | Dispatcher. Owns conversation history, decides which tool to call next, streams final tokens to the SSE channel. | Yes (streaming) |
| **ContentAgent**  | Generates outlines and full Markdown articles. Loaded with publisher-voice context from `reports/<latest>/features.json` + representative-post structure. | Yes (sync)      |
| **AnalysisAgent** | Read-only data service. Reads analyzer reports + LibraryIndex. Returns publisher stats and a small set of representative posts. **Does not call the LLM** — every number traces to `BlogFeatures` per `CLAUDE.md` §12.4. | No              |

Calling AnalysisAgent an "agent" is slightly loose terminology — it is a
read-only service with no LLM. The name is kept to match the user's
"three agents" mental model.

CriticalAgent placeholder: the `agents/` package layout leaves room for
a future `critical_agent.py` and a `critique` tool, but neither is
implemented in this PR. The MainAgent prompt deliberately does not
mention critique capability.

Tools exposed to MainAgent (Gemini function calling):

```
- web_search(query: str, num_results: int = 8)
    Serper-only in v1. Returns list of {title, snippet, url, publisher,
    source_type}. (The sibling also pulls 4 official blog homepages in
    parallel; deferred here — our LibraryIndex already covers those
    same publishers, so a separate parallel scrape is redundant.)

- find_related_posts(publisher: str | None, query: str, k: int = 5)
    Keyword scoring against LibraryIndex post titles + first 500 chars
    of body_md (fetched on demand for top candidates only). No
    embeddings in v1 — pure token-overlap ranking.
    Returns list of PostSummary.

- get_publisher_stats(publisher: str)
    AnalysisAgent reads reports/<latest>/features.json and returns
    aggregated structural stats for that publisher (avg title length,
    median H2 count, code-to-text ratio, etc.). Every number traces
    back to BlogFeatures per CLAUDE.md §12.4.

- generate_article(topic, outline?, audience?, angle?, publisher?)
    Delegates to ContentAgent.generate_article. Returns markdown.
    MainAgent streams this markdown to the client as `token` events
    so it appears in the right-hand DraftPreview as it generates.
```

Hard caps mirror the sibling: max 5 tool iterations per turn; if reached
the LLM gets one final non-tool pass to produce a response.

### 3.5 Conversation history

In-memory `dict[session_id, list[Message]]`, capped at 10 most-recent
turns per session. TTL 30 minutes — sessions reaped lazily on next access.

Single-process assumption (consistent with `CLAUDE.md` §9 Cloud Run
notes: v1 sets `min_instances=1` for demos, concurrency 80). If we ever
need multi-instance, history moves to GCS or Cloud SQL — explicitly not
in this PR.

### 3.6 Prompts

Three prompt blocks live in `agents/prompts.py`, all in Japanese, all
module-level constants:

- `MAIN_SYSTEM_PROMPT` — orchestrator persona. Lists the three publishers,
  the tools available, and the rule: never mention tool names to the user.
  Embeds the publisher hint if provided.
- `CONTENT_SYSTEM_PROMPT` — writer persona. Embeds a publisher-stats block
  and 3 representative-article structural summaries (headings only — no
  full body, to keep token cost down).
- `ANALYSIS_INSIGHT_PROMPT` — placeholder constant for the next iteration.
  Not used in v1 wiring (AnalysisAgent is pure read this round).

**Initial content is a one-time verbatim copy** from the sibling repo's
`backend/service/agent/main_agent.py` (lines 209–285) and
`content_agent.py` (lines 187–289). No code import — only the prompt
strings are lifted, then two mechanical edits applied:

- `{platform}` → `{publisher}` and any references to Zenn / Qiita /
  HackerNews replaced with Anthropic / OpenAI / Google.
- Anything mentioning critique / CriticalAgent is stripped (CriticalAgent
  is deferred — see §3.4).

Templating uses `str.format(**kwargs)` to fill prompt variables. The
`CLAUDE.md` §10 style note bans `.format()` for identifier-style
formatting; prompt templating is treated as a separate, allowed use.

### 3.7 Streaming implementation

Gemini's `google-genai` SDK (already in `requirements.txt`) supports
streaming via `client.aio.models.generate_content_stream(...)`. MainAgent
runs an `async` generator that:

1. Emits `{"type": "session", "session_id": ...}` first.
2. Calls Gemini with the bound tool list (`tools=[...]`).
3. If the model returns a function call, executes it, records both call
   and result in the history, loops (up to 5 iterations).
4. If the model returns text, streams chunks as `{"type": "token", ...}`.
5. Emits `{"type": "source", ...}` for each Serper / library hit gathered
   during the turn (deduped by URL).
6. Emits `{"type": "done"}`.

Errors map to `{"type": "error", "message": ...}` followed by `done`.
The generator never raises out — the client must always see `done`.

### 3.8 API-key rate-limit handling

Two upstream keys: `GEMINI_API_KEY` (LLM) and `SERPER_API_KEY` (web
search). Each is handled independently:

**Gemini hits quota** → core capability gone. The current turn is
terminated. SSE emits:

```
data: {"type": "error", "message": "APIキーの利用上限に達しました。日付が変わるまでお待ちください。"}
data: {"type": "done"}
```

**Serper hits quota** → `web_search` tool returns `[]` plus a logged
warning. The agent continues the turn using `find_related_posts` and
`get_publisher_stats` (both local, key-free). The user is not interrupted.

Detection: HTTP 429 from either provider, plus a defensive scan for
`quota` / `rate_limit` / `RESOURCE_EXHAUSTED` in error bodies (Gemini
sometimes returns 503 with these in the message). Both detections live
in `backend/agents/main_agent.py` and `backend/search/serper.py`
respectively — no try/except sprinkled elsewhere.

The Japanese message is fixed (not interpolated) so it can be unit-tested
verbatim.

---

## 4. Frontend changes

### 4.1 Library page

`app/library/page.tsx` becomes a server component that fetches
`/library/sources` and renders three `SourceColumn`s with real data. Each
`SourceColumn` then calls `/library/sources/{publisher}/posts?limit=20`
(client component) so columns can paginate independently later without a
route change.

New `PostCard.tsx` shows:
- Title (clickable, opens `url` in a new tab).
- Source folder tag (e.g. "claude-docs") in small text.
- Scraped date (relative, e.g. "2 日前").

`EmptySourceCard.tsx` is reused as a loading-state and zero-data fallback.

### 4.2 Chat hooks + types

- `lib/types.ts`: add `Publisher`, `PostSummary`, `PublisherSummary`
  types; replace `Finding` with `Source` in `SseEvent`; remove
  `FindingAxis`.
- `hooks/useChatStream.ts`: rename `findings` → `sources`; session_id
  is captured from the first `session` event and reused on subsequent
  `send()` calls automatically.
- `lib/api.ts`: add `getLibrarySources()`, `getLibraryPosts(publisher, opts)`;
  pass through `session_id` in `chat()`.

### 4.3 Output column

`components/output/DraftPreview.tsx` already renders Markdown via
`react-markdown`. We add a small new `SourcesList.tsx` rendered below
the prose that lists this turn's citations. Nothing more in this PR —
no inline annotations, no axis pills (those wait on critique).

---

## 5. Local dev story

- `docker-compose.yml` rewritten to drop the `db:` service (v1 has no DB)
  and to run `uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload`
  in the backend container. The `frontend` service stays as-is.
- `.env` keys consumed: `GEMINI_API_KEY`, `SERPER_API_KEY`,
  `GCP_PROJECT_ID`, `GCS_BUCKET`. Application Default Credentials for
  GCS work via `gcloud auth application-default login` on the host,
  mounted into the container via `~/.config/gcloud`.
- **`SERPER_API_KEY` already copied** into `tech-content-web/.env` from
  the sibling repo's `.env` (done in this planning round per user
  instruction). `GEMINI_API_KEY` is left untouched — already present.
  Neither file is git-tracked (`.env` is in `.gitignore`).
- `NEXT_PUBLIC_API_URL=http://localhost:8000` in `frontend/.env.local`.
- Verify path: `docker compose up` → open `localhost:3000/library` (see
  real cards) → open `localhost:3000` → ask the chat to draft something
  → article streams into the right panel; sources appear under it.

---

## 6. Implementation order (suggested PR slicing)

Two PRs, in this order. Each is independently mergeable and demo-able.

**PR 1 — Library API + Library page wiring** (no LLM in the loop)
1. `backend/library/publishers.py`, `backend/library/index.py`.
2. `backend/api/main.py` (skeleton), `backend/api/deps.py`,
   `routes/health.py`, `routes/library.py`, `schemas/library.py`.
3. `backend/Dockerfile` CMD change + `docker-compose.yml` cleanup.
4. Frontend `lib/types.ts` / `api.ts` library types + fetchers.
5. Frontend `app/library/page.tsx` + `PostCard.tsx` + edited
   `SourceColumn.tsx`.
6. Smoke: visit `/library`, see all three columns populated.

**PR 2 — Chat API (Main + Content + Analysis) + frontend chat wiring**
1. `backend/search/serper.py`.
2. `backend/agents/{prompts,tools,analysis_agent,content_agent,main_agent}.py`.
3. `backend/chat/session_store.py`.
4. `backend/api/routes/chat.py`, `schemas/chat.py`.
5. Frontend `lib/types.ts` SseEvent shape update,
   `hooks/useChatStream.ts` rename, `DraftPreview` + new `SourcesList`.
6. Smoke: ask "Anthropic 風に Claude Code のチュートリアルを書いて"
   → tool calls happen, sources surface, markdown streams into the
   right panel.

---

## 7. Resolved decisions (recorded for posterity)

All decisions are resolved. Recorded here so the rationale survives.

1. **CriticalAgent — deferred for v1.** Agent dir layout and SSE
   envelope keep room for it to slot in later without breaking changes.
   When added, it will introduce a new `critique` SSE event type
   (additive).

2. **Three agents in v1: Main + Content + Analysis.** Analysis is a
   read-only data service (no LLM); the "agent" naming is loose but
   matches the user's mental model.

3. **Prompts — verbatim copy from sibling repo.** Per user instruction:
   take `MAIN_SYSTEM_PROMPT` and `CONTENT_SYSTEM_PROMPT` text from
   `tech-content-analytics/backend/service/agent/{main,content}_agent.py`,
   apply two mechanical edits (`{platform}` → `{publisher}`, Zenn/Qiita/
   HackerNews → Anthropic/OpenAI/Google), strip critique mentions. No
   code import. Templating syntax: `str.format(**kwargs)`.

4. **Publisher pin in chat — optional (default `None`).** Per user
   choice (Option A). Demo-friendly; no signup-wall feel. Frontend
   renders a small dropdown next to the input.

5. **`/library/posts/{publisher}/{slug}` — implemented in PR 1.** Even
   though the Library page does not consume it, PR 2's
   `find_related_posts` tool will. Keeping it inside PR 1 avoids
   reopening the LibraryIndex module in PR 2.

6. **Session id — server-issued.** Returned via the first SSE event on
   each new conversation; client echoes it on subsequent `send()`
   calls. Future login work will add a `user_id → list[session_id]`
   index in `session_store.py` without changing the wire protocol.

7. **`SERPER_API_KEY` absent — degrade.** `web_search` returns `[]`
   plus a logged warning; the agent continues with local tools.
   Separately from this fall-back: an actively rate-limited Serper
   call also returns `[]` (Gemini quota errors, by contrast, terminate
   the turn — see §3.8).

8. **`SERPER_API_KEY` source — copied from sibling.** Done during this
   planning round. `GEMINI_API_KEY` left untouched (already present
   in `tech-content-web/.env`).

---

## 8. Constraints I am holding to (per `CLAUDE.md`)

- **§4 (data sources locked)** — no new sources, no new GCS folders.
- **§6 (sibling independence)** — no imports from `tech-content-analytics`;
  Serper client, agent loop, and prompts are re-built in this repo.
- **§9 (Cloud Run)** — stateless containers, listen on `$PORT`, lazy-init
  LLM / GCS / library cache, SSE streams chunked (no full-buffer).
- **§10 (no inline comments, propose options first)** — followed.
  Docstrings at module / function level only.
- **§11.1 (Performance Prediction undecided)** — no `finding` / axis
  events in this PR. The frontend type is removed; it (and the
  `critique` event type for the future CriticalAgent) can be re-added
  additively.
- **§12.4 (no invented numbers)** — `get_publisher_stats` only returns
  values that already exist as `BlogFeatures` aggregates in
  `reports/<latest>/features.json`. ContentAgent's prompts only embed
  numbers via that path.

---

## 9. Risks

- **Cold start.** First request after scale-to-zero pays for Gemini
  client init, GCS client init, and LibraryIndex first load
  (one `list_blobs` + ~360 `download_as_text` in parallel). Local
  benchmark before locking in; if > 3 s, add a `min_instances=1` note
  to deploy docs.
- **Gemini tool-leak.** Sibling has 15+ regex patterns stripping fake
  `tool_code` blocks the model sometimes emits as text. I will port
  the spirit (a small set of patterns) but keep it minimal — expand
  only if leaks recur in demo.
- **Serper quota.** Free tier limits are tight. Plan: cap to ≤ 2 Serper
  calls per chat turn (the model can still call `find_related_posts`
  freely since that is local).
- **GCS cost / latency from the API container.** Reading metadata for
  ~360 blobs on cache miss is ~10 s sequential. The LibraryIndex
  loader uses `ThreadPoolExecutor(max_workers=16)` so refresh is ~1–2 s.
