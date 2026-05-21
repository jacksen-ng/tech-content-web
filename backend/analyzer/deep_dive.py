"""Per-publisher deep-dive aggregation for the detailed publisher reports.

Computes three additional dimensions not present in the main report:

1. Content-type breakdown — how many posts are tutorials vs. reference docs
   vs. announcements vs. case studies vs. research.
2. Section-sequence patterns — the most common H2 triplets (first three
   sections of a post), revealing each publisher's default document skeleton.
3. Tech-keyword frequency — top technical terms extracted from titles and H2s,
   revealing each publisher's topical focus.

All computation is deterministic and seeds-consistent with aggregator.py.
Results feed into narrator.py prompts and reporter.py templates.
"""

import random
import re
from collections import Counter
from dataclasses import dataclass, field

from analyzer.extractor import BlogFeatures

_RANDOM_SEED = 42
_TOP_H2_PHRASES = 30
_TOP_SEQUENCES = 10
_TOP_KEYWORDS = 20
_CONTENT_TYPE_TITLE_SAMPLES = 5

_STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "be", "been", "have",
    "has", "had", "do", "does", "did", "will", "would", "could", "should",
    "may", "might", "can", "this", "that", "these", "those", "it", "its",
    "not", "no", "nor", "so", "yet", "both", "either", "neither", "than",
    "such", "about", "above", "after", "before", "between", "into", "through",
    "during", "without", "within", "along", "following", "across", "beyond",
    "plus", "except", "up", "out", "as", "if", "while", "then", "how",
    "what", "when", "where", "why", "which", "who", "your", "our", "their",
    "new", "using", "use", "build", "building", "get", "getting", "set",
    "setting", "add", "adding", "create", "creating", "run", "running",
    "work", "working", "make", "making", "start", "starting", "see", "learn",
    "understanding", "overview", "introduction", "conclusion", "summary",
    "example", "examples", "guide", "guides", "note", "notes", "tip", "tips",
    "step", "steps", "next", "more", "other", "also", "all", "any", "each",
    "related", "resources", "content", "documentation", "docs", "blog",
    "post", "article", "page", "section", "see", "also", "read", "here",
    "go", "try", "need", "want", "way", "ways", "part", "type", "types",
    "via", "per", "vs", "now", "just", "only", "well", "much", "many",
    "most", "some", "few", "one", "two", "three", "first", "last",
}

_WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9\-\.]*[a-zA-Z0-9]|[a-zA-Z]{3,}")

CONTENT_TYPES = ["tutorial", "reference", "announcement", "case_study", "research", "other"]


@dataclass
class PublisherDeepDive:
    publisher_name: str
    content_type_counts: dict[str, int]
    content_type_samples: dict[str, list[str]]
    title_pattern_counts: dict[str, int]
    top_h2_phrases: list[tuple[str, int]]
    h2_position_map: dict[str, str]
    section_sequences: list[tuple[str, int]]
    top_tech_keywords: list[tuple[str, int]]
    all_features: list[BlogFeatures] = field(default_factory=list)


def build_deep_dive(
    publisher_name: str,
    features: list[BlogFeatures],
) -> PublisherDeepDive:
    rng = random.Random(_RANDOM_SEED)

    content_type_counts = {t: 0 for t in CONTENT_TYPES}
    content_type_buckets: dict[str, list[str]] = {t: [] for t in CONTENT_TYPES}
    title_pattern_counts: dict[str, int] = {}

    for f in features:
        content_type_counts[f.content_type] = content_type_counts.get(f.content_type, 0) + 1
        content_type_buckets.setdefault(f.content_type, []).append(f.title)
        title_pattern_counts[f.title_pattern] = title_pattern_counts.get(f.title_pattern, 0) + 1

    content_type_samples = {
        t: rng.sample(titles, min(_CONTENT_TYPE_TITLE_SAMPLES, len(titles)))
        for t, titles in content_type_buckets.items()
        if titles
    }

    h2_phrase_counts = _count_h2_phrases(features)
    top_h2 = sorted(h2_phrase_counts.items(), key=lambda kv: kv[1], reverse=True)[:_TOP_H2_PHRASES]
    h2_position_map = _build_h2_position_map(features, {phrase for phrase, _ in top_h2})

    sequences = _extract_section_sequences(features)
    top_sequences = sorted(sequences.items(), key=lambda kv: kv[1], reverse=True)[:_TOP_SEQUENCES]
    readable_sequences = [(seq.replace("\x00", " → "), count) for seq, count in top_sequences]

    keywords = _extract_tech_keywords(features)
    top_keywords = sorted(keywords.items(), key=lambda kv: kv[1], reverse=True)[:_TOP_KEYWORDS]

    return PublisherDeepDive(
        publisher_name=publisher_name,
        content_type_counts=content_type_counts,
        content_type_samples=content_type_samples,
        title_pattern_counts=title_pattern_counts,
        top_h2_phrases=top_h2,
        h2_position_map=h2_position_map,
        section_sequences=readable_sequences,
        top_tech_keywords=top_keywords,
        all_features=features,
    )


def _count_h2_phrases(features: list[BlogFeatures]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for f in features:
        for h in f.h2_texts:
            key = h.strip().lower()
            if key:
                counts[key] = counts.get(key, 0) + 1
    return counts


def _build_h2_position_map(
    features: list[BlogFeatures],
    target_phrases: set[str],
) -> dict[str, str]:
    phrase_positions: dict[str, list[float]] = {p: [] for p in target_phrases}
    for f in features:
        total = len(f.h2_texts)
        if total == 0:
            continue
        for idx, h in enumerate(f.h2_texts):
            key = h.strip().lower()
            if key in phrase_positions:
                phrase_positions[key].append(idx / total)
    position_map: dict[str, str] = {}
    for phrase, positions in phrase_positions.items():
        if not positions:
            continue
        avg = sum(positions) / len(positions)
        if avg < 0.33:
            position_map[phrase] = "early"
        elif avg < 0.67:
            position_map[phrase] = "middle"
        else:
            position_map[phrase] = "late"
    return position_map


def _extract_section_sequences(features: list[BlogFeatures]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for f in features:
        normalized = [_normalize_h2(h) for h in f.h2_texts[:3]]
        if len(normalized) < 2:
            continue
        key = "\x00".join(normalized)
        counts[key] = counts.get(key, 0) + 1
    return counts


def _normalize_h2(h: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", h.lower()).strip()


def _extract_tech_keywords(features: list[BlogFeatures]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for f in features:
        text = f.title + " " + " ".join(f.h2_texts)
        for word in _WORD_RE.findall(text.lower()):
            if word in _STOPWORDS or len(word) < 3:
                continue
            counts[word] = counts.get(word, 0) + 1
    return counts
