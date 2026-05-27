# Agent Grounding & Style Plan

Lock-in document for the `KnowledgeAgent` + `StyleAgent` rollout. Read this before touching `backend/agents/` or `backend/analyzer/style_export.py`.

## Why this exists

Two failure modes were observed on the chat surface that the thesis demo cannot afford:

1. **Fact drift on "latest" questions.** Gemini answers "what's the newest Claude model" / "compare Codex and Claude Code" from training data even though `web_search` and `find_related_posts` exist as opt-in tools. The model frequently does not invoke them, so released-too-early version numbers and dates leak into the reply.
2. **Style proximity is shallow.** `ContentAgent` only sees four averages + three H2 outlines via `AnalysisAgent.get_publisher_stats`. Richer signals (`title_pattern_counts`, `top_h2_phrases`, `section_sequences`, `content_type_counts`) are already computed by `analyzer/deep_dive.py` and rendered into Markdown reports, but never propagate to the agent layer.

The rollout introduces two parallel agents that sit alongside the existing `AnalysisAgent` (which is preserved as a graceful-degrade fallback):

- **`KnowledgeAgent`** — returns a structured `EvidencePack` for fact-sensitive turns.
- **`StyleAgent`** — loads offline-generated per-publisher style sidecars.

`MainAgent` is extended with a Grounding Gate that triggers `KnowledgeAgent.gather` before the tool loop on fact-sensitive intent. `ContentAgent` consumes both the `EvidencePack` and the `StyleProfile`. The frontend renders per-assistant-message sources collapsed by default in chat mode.

## Locked policies

These three decisions are settled. Re-opening them requires a new scoping discussion — do not change defaults in code without lifting them here first.

| Policy | Choice | Rationale |
|---|---|---|
| Behaviour when no evidence is available | **Conservative hedged description** ("〜という発表があります", "現時点の情報では") | Strict refusal feels broken to the thesis advisor on a demo URL. Hedged language preserves usefulness while removing the false-precision risk. |
| Time window for "latest" / "current" claims | **30 days** | Three publishers (Anthropic / OpenAI / Google) ship roughly monthly in this domain. Anything older than 30 days defaults to `availability=unknown` unless a keyword marker (`preview`, `GA`, `restricted`, etc.) is present in the snippet. |
| Source display in chat mode | **Collapsed by default** | The left conversation panel is narrow; an expanded source list crowds the bubble. A `[N 件のソース]` `<details>` toggle keeps the surface dense while preserving traceability. Draft mode keeps its existing expanded `SourcesList`. |

## Architectural rules

1. **`AnalysisAgent` stays.** Removing it would break the demo on any deployment where the new sidecar has not been generated yet. `StyleAgent.load(publisher)` returning `None` falls back to `AnalysisAgent.get_publisher_stats(publisher)`.
2. **`StyleProfile` re-serialises, it does not recompute.** Every numeric field maps 1:1 to a field on `analyzer.aggregator.Profile` or `analyzer.deep_dive.PublisherDeepDive`. If a needed signal does not exist there, extend the analyzer pipeline rather than computing in the exporter.
3. **Availability is the only LLM-judged field in `FactItem`.** It must always be rendered together with `availability_confidence` and `source_url` — both in the prompt's evidence block and in the frontend availability pill. CLAUDE.md §12.4 carve-out, recorded here so it is not relitigated later.
4. **Grounding Gate respects user toggles.** The gate fires when the regex `_FACT_TRIGGERS` matches AND `ChatRequest.web_search` is true, or when `mode == "draft"` (draft generation always needs grounding regardless of web_search). It never overrides an explicit `web_search=false`.
5. **Prompts stay Japanese.** `EVIDENCE_BLOCK_TEMPLATE`, style-pattern additions to `CONTENT_GENERATION_SYSTEM_PROMPT`, and any hedging language belong in the existing `prompts.py` style: Japanese-first, no inline code comments inside the template strings.

## Data contracts (canonical reference)

Defined in `backend/agents/contracts.py`. TypeScript mirror in `frontend/lib/types.ts`.

```text
FactItem
  claim: str
  source_url: str
  source_title: str
  publisher: str
  availability: "public" | "preview" | "restricted" | "unknown"
  availability_confidence: float  # 0.0 .. 1.0
  published_at: str | None        # ISO 8601 if known
  retrieved_via: "corpus" | "serper"
  snippet: str

EvidencePack
  query: str
  facts: list[FactItem]
  has_recent_evidence: bool       # any FactItem.published_at within 30d of JST now
  generated_at: str
  notes: str                       # e.g. "serper unavailable; corpus only"

StyleProfile
  publisher: str
  publisher_display: str
  post_count: int
  avg_title_chars: int
  avg_h2_count: float
  avg_code_blocks: float
  avg_body_chars: int
  title_pattern_counts: dict[str, int]
  top_h2_phrases: list[tuple[str, int]]
  section_sequences: list[tuple[list[str], int]]
  content_type_counts: dict[str, int]
  sample_titles: list[str]
  sample_opening_paragraphs: list[str]
  representative_outlines: list[list[str]]
  generated_at: str
```

## Trigger regex (Grounding Gate)

```python
_FACT_TRIGGERS = re.compile(
    r"(latest|newest|recent|release[d]?|version|update|compare|vs\.?|"
    r"最新|最近|リリース|バージョン|アップデート|比較|違い|どっち|どちら)",
    re.IGNORECASE,
)
```

Update this regex when expanding language coverage. Do not introduce per-language regexes — keep one pattern so future contributors see the full trigger surface in one place.

## Availability extraction (hybrid)

`KnowledgeAgent._judge_availability(title, snippet) -> tuple[Availability, float]`:

1. **Keyword pre-filter** (deterministic, cheap):
   - `preview` ← `preview`, `beta`, `early access`, `limited preview`, `waitlist`, `プレビュー`, `ベータ`, `限定公開`
   - `restricted` ← `enterprise only`, `private`, `invite-only`, `request access`, `招待制`, `エンタープライズ限定`
   - `public` ← `general availability`, `now available`, `ga`, `open source`, `正式リリース`, `一般提供`
2. **LLM fallback** (`gemini-2.5-flash`, JSON mode): one call per FactItem, expecting `{"availability": "...", "confidence": 0.0..1.0}`. Quota / parse error → `("unknown", 0.5)`.

Posts older than 30 days with no keyword match default to `("unknown", 0.6)` without invoking the LLM (policy 2).

## File layout reference

New:
- `backend/agents/contracts.py`
- `backend/agents/knowledge_agent.py`
- `backend/agents/style_agent.py`
- `backend/analyzer/style_export.py`
- `backend/library/search.py`
- `frontend/components/output/MessageSources.tsx`

Modified:
- `backend/agents/main_agent.py` — gate hook, KnowledgeAgent + StyleAgent wiring
- `backend/agents/content_agent.py` — dual-input signature
- `backend/agents/prompts.py` — `EVIDENCE_BLOCK_TEMPLATE`, content-gen style block
- `backend/agents/tools.py` — plumb evidence/style into `_generate_article`, switch corpus scoring to shared util
- `backend/api/deps.py` — instantiate new agents
- `backend/api/schemas/chat.py` — `SseSource` gains `availability` + `published_at`
- `backend/pipelines/rebuild_knowledge.py` — call style exporter
- `backend/analyzer/storage.py` — `write_style_profile`
- `frontend/lib/types.ts`
- `frontend/hooks/useChatStream.ts`
- `frontend/components/intent/ConversationList.tsx`
- `frontend/components/output/SourcesList.tsx`

After Phase 5 lands, update CLAUDE.md §8a (the "three agents" line is now five) and the §11 changelog hint.
