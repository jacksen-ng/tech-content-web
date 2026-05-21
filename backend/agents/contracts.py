"""Cross-agent dataclass contracts.

Lives in its own module so KnowledgeAgent / StyleAgent / MainAgent /
ContentAgent can all share the same Python types without forming an
import cycle. Anything depending on `agents.contracts` must remain
behaviour-free — no LLM calls, no IO, no logging.

Three shapes:

- FactItem: a single piece of evidence (one corpus hit or one Serper
  result) annotated with availability state. `availability` is the one
  field on these contracts that is LLM-judged rather than directly
  derived from a BlogFeatures field, so callers must always render it
  together with `availability_confidence` and `source_url` — the
  CLAUDE.md §12.4 carve-out, surfaced verbatim by the chat prompt's
  evidence block and by the frontend availability pill.
- EvidencePack: per-turn bundle of FactItems plus the
  `has_recent_evidence` flag the prompt uses to gate hedged language
  for the 30-day "latest" policy.
- StyleProfile: per-publisher structural pattern bundle, hydrated at
  runtime from `reports/<jst-date>/style_profiles/<publisher>.json`.
  Every numeric field maps 1:1 to a field on
  `analyzer.aggregator.Profile` or `analyzer.deep_dive.PublisherDeepDive`
  — the sidecar generator serialises, never recomputes.
"""

from dataclasses import dataclass, field
from typing import Literal


Availability = Literal["public", "preview", "restricted", "unknown"]
RetrievedVia = Literal["corpus", "serper"]


@dataclass
class FactItem:
    claim: str
    source_url: str
    source_title: str
    publisher: str
    availability: Availability
    availability_confidence: float
    published_at: str | None
    retrieved_via: RetrievedVia
    snippet: str


@dataclass
class EvidencePack:
    query: str
    facts: list[FactItem]
    has_recent_evidence: bool
    generated_at: str
    notes: str = ""


@dataclass
class StyleProfile:
    publisher: str
    publisher_display: str
    post_count: int
    avg_title_chars: int
    avg_h2_count: float
    avg_code_blocks: float
    avg_body_chars: int
    title_pattern_counts: dict[str, int] = field(default_factory=dict)
    top_h2_phrases: list[tuple[str, int]] = field(default_factory=list)
    section_sequences: list[tuple[list[str], int]] = field(default_factory=list)
    content_type_counts: dict[str, int] = field(default_factory=dict)
    sample_titles: list[str] = field(default_factory=list)
    sample_opening_paragraphs: list[str] = field(default_factory=list)
    representative_outlines: list[list[str]] = field(default_factory=list)
    generated_at: str = ""
