# Backend Structure (tech-content-web)

> Internal dev doc. For future-me: open this file and you should be able to recall, within 5 minutes, how the backend is organized, how data flows, and where every module boundary lives.
> Architectural rationale lives in `CLAUDE.md` §8/§9. This file only answers "where does code go, how does data move, what do modules promise each other."

> **⚠ Accuracy warning — this doc has drifted from the code (verified 2026-08-11).** Spec 036
> corrected its *deployment* and *dependency* sections (§8, §9, §11) for the move off GCP, but
> the rest still describes an earlier design. Verified missing from `backend/` today:
> `app.py`, `core/gemini.py`, `skills/` (the whole skill-pack mechanism), `chat/orchestrator.py`,
> `chat/routes.py`, `chat/gemini_client.py`, `search/cache.py`. The live backend instead has
> `agents/` (the 5-agent loop), `api/` (routes + schemas + deps), `library/`, and a
> `chat/session_store.py` backed by Upstash Redis. The tree in §1, the flows in §3/§4, and the
> layout in §5 (which still says GCS) should be read as historical design intent, not as a map
> of the current code. **Ground yourself in the code or the `tcw-backend` / `tcw-data-knowledge`
> skills before trusting anything below.** Rewriting this file is its own task.

---

## 0. One-paragraph summary

A FastAPI backend. **Offline**, it scrapes Anthropic / OpenAI / DeepMind official blogs and analyzes them into "good-blog pattern" reports. **Online**, it injects those reports into Gemini's long context on demand using a Claude-Skills-style mechanism, with Serper as a search fallback (cached in GCS to avoid burning API quota).

Deliberately **no traditional RAG** (no vector store, no chunk retrieval). Instead, **context engineering + long context**: knowledge lives as complete markdown skill packs, and Gemini itself decides which pack to load.

---

## 1. Top-level tree

```
backend/
├── app.py                          # FastAPI entrypoint, router registration, DI
├── core/                           # Shared infrastructure
│   ├── config.py                   # Pydantic Settings; single source for env vars
│   ├── logging.py                  # Unified log format; masks API keys
│   ├── gcs.py                      # Cloud Storage client + bucket path constants
│   └── gemini.py                   # Gemini client (lazy init for cold starts)
├── scraper/                        # [Offline] Fetch raw blogs → write to GCS
│   ├── sources/
│   │   ├── base.py                 # RawPost + Source Protocol + RSSSource / LlmsTxtSource / SitemapSource bases + helpers
│   │   ├── anthropic.py            # /news, /engineering, /research (custom HTML parser)
│   │   ├── claude_docs.py          # code.claude.com llms.txt (subclass of LlmsTxtSource)
│   │   ├── openai_codex.py         # developers.openai.com/codex llms.txt (subclass of LlmsTxtSource)
│   │   ├── google_developers.py    # developers.googleblog.com RSS (subclass of RSSSource)
│   │   └── google_opensource.py    # opensource.googleblog.com sitemap (subclass of SitemapSource)
│   ├── runner.py                   # Parallel dispatch across sources
│   └── storage.py                  # Path rules under raw-blogs/
├── analyzer/                       # [Offline] Read raw blogs → extract features → emit reports
│   ├── extractor.py                # Per-post structural feature extraction
│   ├── reporter.py                 # Aggregate features into pattern reports
│   └── storage.py                  # Path rules under knowledge-reports/
├── skills/                         # Claude-Skills-style on-demand knowledge packs
│   ├── registry.py                 # Scan packs/ at startup, build metadata index
│   ├── loader.py                   # Load full markdown by name
│   └── packs/                      # Actual skill files (markdown + frontmatter)
│       ├── blog-structure-patterns.md
│       ├── title-conventions.md
│       └── ...
├── search/                         # Serper search + GCS cache
│   ├── client.py                   # Serper API client
│   └── cache.py                    # GCS-backed cache; check first, call on miss
├── chat/                           # Online conversation pipeline
│   ├── routes.py                   # FastAPI endpoint `/chat` (SSE streaming)
│   ├── orchestrator.py             # Context assembly; decides skill loads
│   └── gemini_client.py            # Gemini wrapper (function calling, retries)
└── pipelines/                      # Offline task entrypoints (cron or manual)
    ├── crawl_all.py                # Run scraper end-to-end
    └── rebuild_knowledge.py        # Run analyzer end-to-end, refresh reports
```

---

## 2. Module boundaries (responsibility + explicit "does not")

| Module | Responsible for | Does NOT do |
|---|---|---|
| `core/` | Shared clients, config, logging | Business logic |
| `scraper/` | HTML/RSS fetch, markdown conversion, GCS write | Feature extraction; calling Gemini |
| `analyzer/` | Read raw → compute features → emit report markdown | Scraping; running in online request path |
| `skills/` | Expose metadata index, load full content by name | Decide *when* to load (that's Gemini's call) |
| `search/` | Serper invocation + cache | Cache conversation state |
| `chat/` | Online conversation orchestration, streaming | Scraping; recomputing features |
| `pipelines/` | Thin entrypoints for offline jobs | Implementation; only composition |

---

## 3. Offline data flow (scrape → analyze → knowledge base)

```mermaid
flowchart LR
    Cron[Vercel Cron] --> P1[pipelines/crawl_all.py]
    P1 --> R[scraper/runner.py]
    R --> S1[sources/anthropic]
    R --> S2[sources/openai]
    R --> S3[sources/deepmind]
    S1 & S2 & S3 --> ST[scraper/storage.py]
    ST --> GCS1[(GCS: raw-blogs/)]

    Cron --> P2[pipelines/rebuild_knowledge.py]
    P2 --> EX[analyzer/extractor.py]
    GCS1 --> EX
    EX --> RP[analyzer/reporter.py]
    RP --> AS[analyzer/storage.py]
    AS --> GCS2[(GCS: knowledge-reports/)]
    GCS2 -.manual or scripted sync.-> PACKS[skills/packs/]
```

**Key boundary**: `knowledge-reports/` → `skills/packs/` is **not auto-synced**. After each analyzer run I review the output before promoting it into a skill pack. Reason: skill packs are what Gemini "learns" from — quality matters more than freshness, and a bad pack will distort every online response.

**Two-step fetch inside each source**: RSS-backed sources (`openai`, `deepmind`) only yield title / summary / link; the analyzer needs the full article body. Each source's `fetch_posts()` is responsible for the second fetch — request each link's HTML and convert to markdown. The `anthropic` source parses HTML directly (no RSS), so it captures the body in a single pass. This complexity is contained inside `scraper/sources/*`; the rest of the pipeline only sees complete `RawPost` objects with `body_md` populated.

---

## 4. Online data flow (user conversation)

```mermaid
sequenceDiagram
    participant U as Frontend
    participant R as chat/routes
    participant O as chat/orchestrator
    participant SK as skills/registry
    participant LD as skills/loader
    participant SC as search/cache
    participant G as Gemini

    U->>R: POST /chat (message, SSE)
    R->>O: handle(message)
    O->>SK: list_metadata()
    SK-->>O: [SkillMeta...]
    O->>G: system + skill_metadata + tools(load_skill, web_search) + user message

    alt Gemini chooses to load a skill
        G-->>O: tool_call load_skill("blog-structure-patterns")
        O->>LD: load(name)
        LD-->>O: full markdown
        O->>G: continue (skill injected into context)
    end

    alt Gemini chooses to search
        G-->>O: tool_call web_search(query)
        O->>SC: get_or_fetch(query)
        SC-->>O: results (from cache or Serper)
        O->>G: continue
    end

    G-->>O: streaming tokens
    O-->>R: SSE chunks
    R-->>U: SSE chunks
```

**Where context engineering shows up**: the first prompt sent to Gemini contains only skill **metadata** (`name + description + when_to_use`), never the full markdown. Gemini decides which packs are relevant and pulls them via `load_skill`. This keeps long context populated only with content the model actually asked for, instead of being drowned by tens of thousands of tokens of pre-loaded reports.

---

## 5. GCS bucket layout

Single bucket per environment, partitioned by prefix:

```
gs://tech-content-web-{env}/
├── raw-blogs/
│   ├── anthropic/{scrape-date}/{slug}.json
│   ├── openai/{scrape-date}/{slug}.json
│   └── deepmind/{scrape-date}/{slug}.json
├── knowledge-reports/
│   ├── blog-structure-patterns.md
│   ├── title-conventions.md
│   └── code-to-prose-ratio.md
└── search-cache/
    └── {sha256-of-normalized-query}.json
```

The date segment in `raw-blogs/` paths is the **scrape date** (when the runner saved the object), not the article's publish date. This keeps "today's scrape" trivially listable (`gs://.../<source>/$(date +%F)/`) and lets the CI smoke test verify a fresh run landed something. The article's `published_at` is preserved inside each JSON body.

`raw-blogs/*.json`:

```json
{
  "source": "anthropic",
  "url": "...",
  "title": "...",
  "body_md": "...",
  "published_at": "2026-04-01T00:00:00Z",
  "scraped_at": "2026-05-17T03:00:00Z"
}
```

`search-cache/*.json`:

```json
{
  "query": "...",
  "normalized_query": "...",
  "results": [...],
  "fetched_at": "...",
  "ttl_days": 7
}
```

**Why partition raw-blogs by date**: makes prefix listing ergonomic for debugging ("what did we scrape on this day?") and makes time-windowed backfills straightforward.

---

## 6. Skill loading contract

### 6.1 Skill file format

Every `skills/packs/*.md` must carry frontmatter:

```markdown
---
name: blog-structure-patterns
description: Section structure, H2 frequency, and code-to-prose ratio patterns across the three official blogs
when_to_use: When the user asks about how many sections a blog should have, how to organize chapters, or whether their draft conforms to industry norms
---

# Actual content (markdown, can be long)
...
```

All three fields are mandatory:
- `name` — globally unique; used as the `load_skill` tool parameter
- `description` — one-line summary shown to Gemini
- `when_to_use` — routing hint shown to Gemini; the most important field for selection quality

### 6.2 Registry behavior

Scan `packs/` once at startup, parse frontmatter, build an in-memory index. **Do not read markdown bodies at startup** — that would slow boot and waste memory.

```python
@dataclass
class SkillMeta:
    name: str
    description: str
    when_to_use: str
    path: Path

class SkillRegistry:
    def list_metadata(self) -> list[SkillMeta]: ...
    def get(self, name: str) -> SkillMeta | None: ...
```

### 6.3 Loader behavior

Read the full file from disk by name. **No in-memory caching in v1** — add it only when profiling proves it matters.

```python
class SkillLoader:
    def load(self, name: str) -> str: ...
```

### 6.4 Tools exposed to Gemini

```
tool: load_skill
  description: Load the full content of a skill pack into the conversation context
  params: { name: string }
  returns: string (markdown)

tool: web_search
  description: Search the live web for fresh information (cached)
  params: { query: string }
  returns: list of search results
```

---

## 7. Key I/O contracts (dataclass + Protocol sketches)

```python
# scraper/sources/base.py
from typing import Protocol
from datetime import datetime
from dataclasses import dataclass

@dataclass
class RawPost:
    source: str
    url: str
    title: str
    body_md: str
    published_at: datetime
    scraped_at: datetime

class Source(Protocol):
    name: str
    def fetch_posts(self, since: datetime | None = None) -> list[RawPost]: ...

# analyzer/extractor.py

@dataclass
class BlogFeatures:
    url: str
    title_length: int
    h2_count: int
    code_to_prose_ratio: float
    opening_hook_type: str
    section_lengths: list[int]

def extract(post: RawPost) -> BlogFeatures: ...

# search/cache.py
@dataclass
class SearchResult:
    query: str
    items: list[dict]
    fetched_at: datetime
    from_cache: bool

class SearchCache:
    def get_or_fetch(self, query: str, ttl_days: int = 7) -> SearchResult: ...
```

**`Source.fetch_posts` contract**: implementations must return `RawPost` objects with `body_md` already populated. For RSS-backed sources this means a per-item second HTTP fetch (RSS gives only summary). For HTML-scraped sources, body extraction happens in the same pass. The pipeline downstream of `scraper/` assumes `body_md` is non-empty.

---

## 8. Dependencies and intent

| Package | Used by | Notes |
|---|---|---|
| `fastapi` | `app.py`, `chat/routes.py` | Required for SSE streaming |
| `pydantic-settings` | `core/config.py` | Replaces hand-rolled `os.environ` |
| `boto3` | `core/object_store.py` | S3-compatible SDK; the store is Cloudflare R2 |
| `upstash-redis` | `chat/session_store.py` | REST client for the session store |
| `google-genai` | `core/gemini.py` | New Gemini SDK (not legacy vertexai) |
| `httpx` | `search/client.py`, `scraper/sources/*` | Async HTTP |
| `feedparser` | `scraper/sources/openai.py`, `deepmind.py` | RSS parsing (carried over from ai-news) |
| `markdownify` | `scraper/sources/*` | HTML → markdown conversion for `body_md` |
| `langchain` | **Not used in v1** | Avoid abstraction tax until an orchestration problem genuinely needs it |
| `tiktoken` or equivalent | `chat/orchestrator.py` | Token counting; decides whether to split |

**Stance on LangChain**: skip for now. The orchestrator logic (fetch metadata, build prompt, handle tool_call loop) is more readable in plain Python than via LangChain abstractions. If multi-agent graphs or complex routing become real, revisit with LangGraph.

---

## 9. Deployment mapping

Cross-reference to `CLAUDE.md` §9:

- The FastAPI app → Vercel project `tech-content-backend`, zero-config Python detection via `backend/main.py` (online)
- The daily crawl → the `/cron/crawl` route in that same app, fired by Vercel Cron at `0 23 * * *` UTC and authenticated with `CRON_SECRET`. `pipelines/crawl_all.py` remains the local/CLI entrypoint for the same work
- `pipelines/rebuild_knowledge.py` → run on demand via `scripts/analyze.sh` (offline, local)
- Object storage → Cloudflare R2 bucket `tech-content-web-raw`, reached over the S3 API with `S3_*` credentials
- Sessions → Upstash Redis
- API keys → Vercel project environment variables, injected at container start
- Relational DB → **not required in v1**; persistence is R2 objects plus Redis sessions. Introduce only when user state demands it (see the `tcw-db` skill — the engine choice is open).

---

## 10. Open questions and known risks

| # | Topic | Current stance | Signal that forces a re-decision |
|---|---|---|---|
| 1 | Auto-sync `knowledge-reports/` → `skills/packs/` | Manual | Report count > 20 makes manual curation impractical |
| 2 | Serper cache TTL | Default 7 days | Reports of "stale-but-cached" answers |
| 3 | Gemini long-context slicing strategy | Single shot, no slicing | Request exceeds 1M tokens, or latency breaches the serverless function timeout |
| 4 | Offline trigger | Vercel Cron hitting `/cron/crawl` | Job dependencies grow; consider a queue / workflow runner |
| 5 | A scraper breaks due to upstream redesign | Each source fails independently and is skipped | `sources/base.py` wraps every fetch in try/log/skip |
| 6 | Skill in-memory cache | Off in v1 | Skill load latency p99 > 100ms |

---

## 11. Provenance / borrowed implementations

Several modules port code from the author's earlier project at `~/Documents/GitHub/ai-news` (an AWS-based AI news scraper: EventBridge + Lambda + S3). Most of the scraping business logic was portable.

Note the round trip: this repo originally translated that AWS pattern onto GCP (Cloud Scheduler + Cloud Run Job + GCS), then spec 035 moved to Vercel + Cloudflare R2. Because R2 speaks the S3 API, the storage layer is back on `boto3` — closer to the `ai-news` original than the intermediate GCP version was.

**Reused components and their origins**:

| This repo | Origin in `ai-news` | Adaptation needed |
|---|---|---|
| `scraper/sources/base.py` (`RawPost`, `Source`) | `src/sources/base.py` (`Article`, `BaseSource`) | Rename, add `body_md` and `scraped_at` fields |
| `scraper/sources/anthropic.py` | `src/sources/anthropic.py` | Near-identical; ensure body capture in same pass |
| `scraper/sources/openai.py`, `deepmind.py` | `src/sources/rss_source.py` (one generic RSS source, split per-publisher here) | Split into two files; add per-item body fetch + markdownify |
| `scraper/storage.py` | `src/news_cache.py` | Keeps `boto3`; points at the R2 S3 endpoint via `core/object_store.py` |
| `pipelines/crawl_all.py` | `src/handler.py` (orchestration loop only) | Drop email / SES / summarizer / dedup branches |

**Deliberately not borrowed**:

- `ai-news/src/dedup.py` — that project dedupes URLs to avoid re-emailing the same article. Here, every scrape run overwrites the target key in object storage (`upload_from_string` is atomic, so it's equivalent to "delete then create"). No separate dedup state needed; the most recent scrape always wins.
- `ai-news/src/summarizer.py` — generates a daily Gemini briefing for email. Different purpose from this repo's `analyzer/` (structural feature extraction).
- `ai-news/src/email_sender.py`, `users.py`, `api/` — email, user accounts, subscription HTTP API. All out of scope.

**Deployment translation**:

| AWS (ai-news) | This repo (Vercel + Cloudflare) |
|---|---|
| EventBridge cron rule | Vercel Cron entry in `backend/vercel.json` (same cron syntax) |
| Lambda function | the `/cron/crawl` route in the same FastAPI app |
| S3 bucket | Cloudflare R2 bucket (S3 API) |
| SAM `template.yaml` | `backend/vercel.json` + the Vercel Git integration |
| `boto3` | `boto3` (unchanged — R2 speaks S3) |

---

## 11b. Scraping policy and per-source mechanics

### Anthropic Terms-of-Service stance

`anthropic.com/robots.txt` is fully open (`Allow: /`) and `code.claude.com/robots.txt` only blocks CDN / Next.js internals, but Anthropic's Consumer Terms §3 explicitly prohibits crawling "our Services" outside of API access. The two signals conflict.

For this project (academic thesis demo, non-commercial, no republishing, ~150 pages total refreshed daily), we proceed under the more permissive robots.txt signal with the following mitigations baked into code:

- `core.config.USER_AGENT` identifies the bot honestly with a contact email
- `core.config.REQUEST_DELAY_SECONDS` (default 1.0) inserted between every body fetch via `fetch_body_as_markdown` / `fetch_raw_text`
- HTTP 429 / 403 surfaces as `RateLimitedError`; the offending source stops immediately rather than retry
- All scraped content stays in a private GCS bucket; never republished
- Revisit if the project moves to public / commercial deployment

### `llms.txt` + `.md` URL convention (Claude Docs and OpenAI Codex)

Both `code.claude.com/docs/` and `developers.openai.com/codex/` publish a structured markdown index file (`llms.txt`) listing every doc page with title, URL, and description. Both sites also serve a `.md` twin for every doc URL (e.g. `/docs/en/overview` → `/docs/en/overview.md`) returning the raw markdown source. OpenAI's `codex/llms.txt` is explicit about the convention: *"Each page has a Markdown twin at `/codex/<slug>.md` for direct ingestion."*

The shared `LlmsTxtSource` base class in `scraper/sources/base.py` encapsulates this pattern: fetch index → filter URLs by regex → fetch each `.md` → wrap with source header → emit `RawPost`. Concrete sources reduce to a handful of class attributes (`index_url`, `url_pattern`, `enabled_flag`, `slug_strip_prefix_parts`). Any future llms.txt-style docs site (e.g. if Anthropic ships one for anthropic.com itself, or new providers adopt the convention) is a ~5-line subclass.

The `url` field stored on `RawPost` for both sources is the human-readable URL (without `.md`) so following the link opens the rendered docs page.

### Per-source config overrides

The global RSS defaults (`MAX_ARTICLES_PER_SOURCE=5`, `SCRAPE_CUTOFF_HOURS=168`) apply to OpenAI / DeepMind. Two sources have their own knobs:

| Source | Limit env var | Cutoff env var | Kill switch |
|---|---|---|---|
| Anthropic | `ANTHROPIC_MAX_ARTICLES` (default 30) | `ANTHROPIC_CUTOFF_HOURS` (default unset = no cutoff) | — |
| Claude Docs | none (whole `llms.txt`) | none | `CLAUDE_DOCS_ENABLED` (default true) |
| OpenAI Codex | none (whole `/codex/llms.txt`) | none | `OPENAI_CODEX_ENABLED` (default true) |
| Google Developers | hardcoded 20 (matches RSS feed size) | none | — |
| Google Open Source | hardcoded 30 (newest from sitemap) | none | — |

Anthropic's higher limit and no cutoff are deliberate: structural patterns for skill packs don't care about recency, and the engineering blog is the highest-value exemplar in the corpus.

### Source URL header inside body_md

Every scraped post's `body_md` is prepended with a markdown blockquote pointing back at the original:

```
> **Source:** [https://...](https://...)
> **Published:** 2026-04-08

<actual article markdown>
```

The same URL is also present as a top-level `url` field in the JSON envelope. The redundancy is intentional — programmatic consumers use the JSON field; a human reading the markdown directly (or rendering it) sees a clickable link immediately.

---

## 12. Out of scope (anti-scope-creep list)

- **User accounts / auth** — not needed for v1 demo
- **Conversation history persistence** — session-only in v1
- **Vector database** — deliberately avoided; long context + skill loading replaces it
- **Multi-language UI** — frontend concern, not backend
- **Qiita / Zenn / HackerNews ingestion** — explicitly out (even though §6 boundary is now independent, the three official blogs remain the only v1 sources)
