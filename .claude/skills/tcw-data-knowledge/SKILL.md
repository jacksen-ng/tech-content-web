---
name: tcw-data-knowledge
description: Data, crawler, and quality-construct domain context for tech-content-web. Load when working on the scraper/crawler, the locked data sources, the R2 raw layout, the analyzer (BlogFeatures, style sidecars), or the 3-axis quality construct. Holds the LOCKED source list and the hard "never invent quality numbers" red line.
---

# tcw-data-knowledge

> **Snapshot — verify before trusting.** The locked source list and the "never invent numbers" red line are policy and do NOT drift. But scraper module paths, the `BlogFeatures` field set, and report layouts are point-in-time — per harness-engineering Phase 3.5, Read/Grep the live code before citing a field or path (especially before rendering any number).
> **`analyzer/` IS built** (verified 2026-05-29): `backend/analyzer/extractor.py` defines `@dataclass BlogFeatures` (~L82) with `extract(post: RawPost) -> BlogFeatures` (~L105); `reports/2026-05-20/` exists. The old "analyzer not yet built" note in CLAUDE.md was stale. So a needed metric usually CAN be traced — Read `extractor.py` for the exact field set before citing one; only raise a gap if the specific field genuinely isn't there.
> **Ground-truth anchors:** scraper sources `backend/scraper/` · crawl pipeline `backend/pipelines/` · analyzer `backend/analyzer/{extractor,aggregator,deep_dive,narrator,reporter,storage,style_export}.py` · config `backend/core/config.py` · reports `reports/<jst-date>/{features.json,style_profiles/{publisher}.json}` · `docs/backend-structure.md` §11b.

## The six data sources (LOCKED — do not extend without a scope discussion)
Scraped daily at 23:00 UTC by Vercel Cron hitting `/cron/crawl` (`backend/api/routes/cron.py` → `scraper.runner.run_all`). Mechanics in `docs/backend-structure.md` §11b.

| Source | URL | Mechanism | ~daily |
|---|---|---|---|
| Anthropic blog | `anthropic.com/news` + `/engineering` + `/research` | Custom HTML parser (next.js JSON extraction) | ~80 |
| Claude Code docs | `code.claude.com/docs/llms.txt` → `.md` twins | `LlmsTxtSource` | ~130 |
| OpenAI Codex docs | `developers.openai.com/codex/llms.txt` → `.md` twins | `LlmsTxtSource` | ~80 |
| OpenAI Developers blog | `developers.openai.com/sitemap-index.xml` → `/blog/*` (AI-coding slug whitelist) | `SitemapSource` | 8 (whitelist) |
| Google Developers blog | `developers.googleblog.com/feeds/posts/default` | `RSSSource` | ~20 |
| Google Open Source blog | `opensource.googleblog.com/sitemap.xml` | `SitemapSource` | ~30 |

These are **ground-truth exemplars** of high-signal AI-coding-adjacent writing. Chosen because they are the most-cited primary sources, have consistent editorial standards, and are robots.txt-permissive with `.md` twins or stable feeds.

**OpenAI two-pipeline split:** `developers.openai.com` is crawled by two separate sources kept physically apart by source name (and therefore object-key prefix): `openai-codex` (the `/codex/` docs via `LlmsTxtSource` — a grounding base, never scored as articles per §6) and `openai-blog` (the `/blog/` posts via `SitemapSource`). The blog uses an explicit slug whitelist (`_AI_CODING_SLUGS` in `backend/scraper/sources/openai_blog.py`) instead of a downstream keyword filter: `SitemapSource` keeps the page nav in the body, and that nav mentions "Codex / Agents / API", so a content filter like `is_vibe_coding` flags every post (verified — all 18 blog posts passed, including audio/realtime). The slug whitelist is the robust gate; revisit it as new on-topic blog posts ship.

**Dropped (do not re-add without re-justifying scope):** `openai.com/news` (body pages 403 to non-browser clients via Cloudflare); `deepmind.google/blog` (redundant with Google Developers + Google Open Source).

**Out of scope for v1:** Qiita, Zenn, HackerNews, dev.to, OpenAI cookbook, `/api/` and `/chatgpt/` sections of developers.openai.com. Adding any source = new respectful-crawler review + new object-key prefix + new smoke test + scope re-justification against the AI-coding / vibe-coding / harness-engineering vertical.

## R2 raw layout
`gs://tech-content-web-raw/raw-blogs/<source>/<scrape-date>/<slug>.json`. The analyzer (built — see `backend/analyzer/`) reads from here and produces structural-pattern reports (`reports/<jst-date>/`) that become Claude-Skills-style knowledge packs for Gemini.

## The 3-axis quality construct (thesis framing)
"Good technical content" is multidimensional — do NOT collapse to a single score.

| Axis | Measures | Surfaces as |
|---|---|---|
| **Structural Coherence** | title/body length, H2 count, code-to-text ratio, z-scored vs the AI-coding-corpus baseline | inline indicators ("2.1σ longer than typical Anthropic posts") |
| **Audience Fit** | composite difficulty (kanji ratio / term density / sentence length / code complexity) vs declared reader level | difficulty meter updating as the user types |
| **Performance Prediction** | embedding-based percentile vs high-likes / low-likes neighbors | "predicted engagement band" with explicit uncertainty |

Performance Prediction is a **prediction, not a measurement** — the article is unpublished. The UI must never claim more certainty than the signal supports. (Still a live thesis tension — see CLAUDE.md §11.1; do not render UI assuming it is settled.)

## Hard red line — never invent quality numbers
Every numerical claim in any critique/quality surface MUST trace to a computed dataclass from this repo's `analyzer/` (`BlogFeatures` in `backend/analyzer/extractor.py`). If a needed field genuinely isn't computed there, **raise it as a gap — do not fabricate a plausible value.**
- **Sole carve-out:** `FactItem.availability` is LLM-judged, not derived from BlogFeatures. It must therefore ALWAYS render with its `availability_confidence` and `source_url` (in the prompt evidence block and the frontend pill alike). Do not extend this carve-out to other fields without a scope discussion.

## Style sidecars (landed)
`analyzer/style_export.py::serialize_style_profile` writes `reports/<jst-date>/style_profiles/{publisher}.json` offline. `StyleAgent.load()` hydrates at runtime; a missing sidecar falls back to `AnalysisAgent.get_publisher_stats`. `analyzer/narrator.py` runs offline on `gemini-2.5-flash-lite`.

## Sibling repo boundary
`tech-content-analysis` is **independent**. Do not import from it, call into it, or assume it exposes anything. Build scoring / scraping / baselines **here** even if it overlaps. Convergence is a future decision, not a current assumption.

## Conventions
snake_case, 4-space, f-strings, no inline comments. Exception: long module docstrings recording threshold derivations are intentional and should be preserved (they document the thesis) — the no-comments rule is about inline comments only.
