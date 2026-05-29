"""Aggregate per-post BlogFeatures into per-publisher and per-source profiles.

Produces two parallel views of the same data:

- **Publisher-level (3 buckets)**: Anthropic, OpenAI, Google. This is the
  primary axis the user asked for ("3-way comparison").
- **Source-level (5 buckets)**: matches the on-disk source folder names.
  Same shape, used as a sub-section in the report for finer granularity.

The `Profile` dataclass is shared between both levels; only the bucket
names and the `sources_included` field distinguish them. This keeps the
reporter logic uniform.

Random sampling uses a fixed seed so a re-run produces identical samples,
which lets the user spot-check numbers against the features.json sidecar
without chasing a moving target between runs.
"""

import random
import statistics
from dataclasses import dataclass, field

from analyzer.extractor import BlogFeatures

PUBLISHER_MAP: dict[str, str] = {
    "anthropic": "Anthropic",
    "claude-docs": "Anthropic",
    "openai-codex": "OpenAI",
    "openai-blog": "OpenAI",
    "google-developers": "Google",
    "google-opensource": "Google",
}

PUBLISHER_ORDER = ["Anthropic", "OpenAI", "Google"]
SOURCE_ORDER = [
    "anthropic",
    "claude-docs",
    "openai-codex",
    "openai-blog",
    "google-developers",
    "google-opensource",
]

_RANDOM_SEED = 42
_TITLE_RANDOM_SAMPLES = 5
_TITLE_EXTREME_SAMPLES = 5
_H2_SAMPLES = 30
_OPENING_SAMPLES = 3
_VIBE_TITLE_SAMPLES = 8


@dataclass
class FieldStats:
    mean: float
    median: float
    p25: float
    p75: float
    std: float
    min: float
    max: float

    @classmethod
    def from_values(cls, values: list[float]) -> "FieldStats":
        if not values:
            return cls(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        if len(values) == 1:
            v = float(values[0])
            return cls(v, v, v, v, 0.0, v, v)
        quartiles = statistics.quantiles(values, n=4)
        return cls(
            mean=round(statistics.fmean(values), 2),
            median=round(statistics.median(values), 2),
            p25=round(quartiles[0], 2),
            p75=round(quartiles[2], 2),
            std=round(statistics.pstdev(values), 2),
            min=round(min(values), 2),
            max=round(max(values), 2),
        )


@dataclass
class Profile:
    name: str
    sources_included: list[str]
    post_count: int
    vibe_coding_count: int
    title_char_count: FieldStats
    title_word_count: FieldStats
    body_word_count: FieldStats
    h2_count: FieldStats
    code_block_count: FieldStats
    code_to_prose_ratio: FieldStats
    link_density_per_1k_words: FieldStats
    avg_sentence_words: FieldStats
    sample_titles: list[str] = field(default_factory=list)
    sample_h2s: list[str] = field(default_factory=list)
    sample_opening_paragraphs: list[str] = field(default_factory=list)
    sample_vibe_coding_titles: list[str] = field(default_factory=list)


@dataclass
class VibeCodingPool:
    """Vibe-coding posts pooled across all publishers — fuel for the deep-dive section."""

    post_count: int
    publisher_breakdown: dict[str, int]
    top_h2_phrases: list[tuple[str, int]]
    sample_titles: list[str]
    sample_h2s: list[str]


def aggregate(features: list[BlogFeatures]) -> dict:
    """Compute publisher and source profiles plus the vibe-coding pool.

    Returns:
        {
            "publishers": {publisher_name: Profile, ...},
            "sources":    {source_name: Profile, ...},
            "vibe_coding": VibeCodingPool,
        }
    """

    rng = random.Random(_RANDOM_SEED)

    publishers: dict[str, list[BlogFeatures]] = {p: [] for p in PUBLISHER_ORDER}
    sources: dict[str, list[BlogFeatures]] = {s: [] for s in SOURCE_ORDER}
    for f in features:
        sources.setdefault(f.source, []).append(f)
        pub = PUBLISHER_MAP.get(f.source)
        if pub:
            publishers.setdefault(pub, []).append(f)

    publisher_profiles = {
        name: _build_profile(
            name=name,
            sources_included=sorted({f.source for f in feats}),
            feats=feats,
            rng=rng,
        )
        for name, feats in publishers.items()
    }
    source_profiles = {
        name: _build_profile(
            name=name,
            sources_included=[name],
            feats=feats,
            rng=rng,
        )
        for name, feats in sources.items()
    }
    vibe_pool = _build_vibe_pool(features, rng)

    return {
        "publishers": publisher_profiles,
        "sources": source_profiles,
        "vibe_coding": vibe_pool,
    }


def _build_profile(
    name: str,
    sources_included: list[str],
    feats: list[BlogFeatures],
    rng: random.Random,
) -> Profile:
    return Profile(
        name=name,
        sources_included=sources_included,
        post_count=len(feats),
        vibe_coding_count=sum(1 for f in feats if f.is_vibe_coding),
        title_char_count=FieldStats.from_values([f.title_char_count for f in feats]),
        title_word_count=FieldStats.from_values([f.title_word_count for f in feats]),
        body_word_count=FieldStats.from_values([f.body_word_count for f in feats]),
        h2_count=FieldStats.from_values([f.h2_count for f in feats]),
        code_block_count=FieldStats.from_values([f.code_block_count for f in feats]),
        code_to_prose_ratio=FieldStats.from_values([f.code_to_prose_ratio for f in feats]),
        link_density_per_1k_words=FieldStats.from_values(
            [f.link_density_per_1k_words for f in feats]
        ),
        avg_sentence_words=FieldStats.from_values([f.avg_sentence_words for f in feats]),
        sample_titles=_sample_titles(feats, rng),
        sample_h2s=_sample_h2s(feats, rng),
        sample_opening_paragraphs=_sample_openings(feats, rng),
        sample_vibe_coding_titles=_sample_vibe_titles(feats, rng),
    )


def _sample_titles(feats: list[BlogFeatures], rng: random.Random) -> list[str]:
    if not feats:
        return []
    by_len = sorted(feats, key=lambda f: f.title_char_count)
    shortest = [f.title for f in by_len[:_TITLE_EXTREME_SAMPLES]]
    longest = [f.title for f in by_len[-_TITLE_EXTREME_SAMPLES:]]
    pool = [f.title for f in feats]
    random_sample = rng.sample(pool, min(_TITLE_RANDOM_SAMPLES, len(pool)))
    seen: set[str] = set()
    out: list[str] = []
    for t in shortest + random_sample + longest:
        if t in seen:
            continue
        seen.add(t)
        out.append(t)
    return out


def _sample_h2s(feats: list[BlogFeatures], rng: random.Random) -> list[str]:
    pool: list[str] = []
    for f in feats:
        pool.extend(f.h2_texts)
    if not pool:
        return []
    return rng.sample(pool, min(_H2_SAMPLES, len(pool)))


def _sample_openings(feats: list[BlogFeatures], rng: random.Random) -> list[str]:
    candidates = [f.opening_paragraph for f in feats if f.opening_paragraph]
    if not candidates:
        return []
    sampled = rng.sample(candidates, min(_OPENING_SAMPLES, len(candidates)))
    return [_truncate(p, 500) for p in sampled]


def _sample_vibe_titles(feats: list[BlogFeatures], rng: random.Random) -> list[str]:
    pool = [f.title for f in feats if f.is_vibe_coding]
    if not pool:
        return []
    return rng.sample(pool, min(_VIBE_TITLE_SAMPLES, len(pool)))


def _build_vibe_pool(features: list[BlogFeatures], rng: random.Random) -> VibeCodingPool:
    vibe = [f for f in features if f.is_vibe_coding]
    breakdown: dict[str, int] = {p: 0 for p in PUBLISHER_ORDER}
    for f in vibe:
        pub = PUBLISHER_MAP.get(f.source)
        if pub:
            breakdown[pub] += 1
    h2_pool: list[str] = []
    for f in vibe:
        h2_pool.extend(h.strip() for h in f.h2_texts)
    counts: dict[str, int] = {}
    for h in h2_pool:
        key = h.lower()
        counts[key] = counts.get(key, 0) + 1
    top = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:20]
    sample_titles = (
        rng.sample([f.title for f in vibe], min(15, len(vibe))) if vibe else []
    )
    sample_h2s = rng.sample(h2_pool, min(30, len(h2_pool))) if h2_pool else []
    return VibeCodingPool(
        post_count=len(vibe),
        publisher_breakdown=breakdown,
        top_h2_phrases=top,
        sample_titles=sample_titles,
        sample_h2s=sample_h2s,
    )


def _truncate(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[:limit].rstrip() + "..."
