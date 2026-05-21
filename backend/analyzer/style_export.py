"""Re-serialise aggregator + deep_dive results into a runtime style sidecar.

Pure function: no LLM, no IO, no logging. The output dict is JSON-safe
and matches the `agents.contracts.StyleProfile` shape one-to-one.

Mapping is re-serialisation only — never recompute. If a needed signal
is missing from `aggregator.Profile` or `deep_dive.PublisherDeepDive`,
extend those modules upstream rather than computing in the exporter.

`body_char_count` is the one field that the `Profile` dataclass does
not carry directly (it tracks word count), so we read it back from the
original features list. The chars mean matches the unit
`AnalysisAgent.get_publisher_stats` returns today, which preserves
parity if a caller falls back from StyleAgent to AnalysisAgent.
"""

from datetime import datetime

from analyzer.aggregator import Profile
from analyzer.deep_dive import PublisherDeepDive
from analyzer.extractor import BlogFeatures


_REPRESENTATIVE_OUTLINE_K = 3
_REPRESENTATIVE_OUTLINE_H2_LIMIT = 6


def serialize_style_profile(
    publisher: str,
    publisher_display: str,
    profile: Profile,
    deep_dive: PublisherDeepDive,
    features: list[BlogFeatures],
    generated_at: datetime,
) -> dict:
    body_char_values = [f.body_char_count for f in features if f.body_char_count]
    avg_body_chars = int(sum(body_char_values) / len(body_char_values)) if body_char_values else 0

    return {
        "publisher": publisher,
        "publisher_display": publisher_display,
        "post_count": profile.post_count,
        "avg_title_chars": int(profile.title_char_count.mean),
        "avg_h2_count": round(profile.h2_count.mean, 1),
        "avg_code_blocks": round(profile.code_block_count.mean, 1),
        "avg_body_chars": avg_body_chars,
        "title_pattern_counts": dict(deep_dive.title_pattern_counts),
        "top_h2_phrases": [[phrase, count] for phrase, count in deep_dive.top_h2_phrases],
        "section_sequences": [
            [_split_sequence(seq), count] for seq, count in deep_dive.section_sequences
        ],
        "content_type_counts": dict(deep_dive.content_type_counts),
        "sample_titles": list(profile.sample_titles),
        "sample_opening_paragraphs": list(profile.sample_opening_paragraphs),
        "representative_outlines": _representative_outlines(features),
        "generated_at": generated_at.isoformat(),
    }


def _split_sequence(seq: str) -> list[str]:
    return [s.strip() for s in seq.split(" → ") if s.strip()]


def _representative_outlines(features: list[BlogFeatures]) -> list[list[str]]:
    scored = [
        (f, len(f.h2_texts), f.body_word_count or 0)
        for f in features
        if f.h2_texts
    ]
    scored.sort(key=lambda x: (x[1], x[2]), reverse=True)
    out: list[list[str]] = []
    for f, _h2, _words in scored[: _REPRESENTATIVE_OUTLINE_K * 3]:
        cleaned = [
            _strip_markdown_emphasis(h)
            for h in f.h2_texts[:_REPRESENTATIVE_OUTLINE_H2_LIMIT]
        ]
        cleaned = [c for c in cleaned if c]
        if cleaned and len(out) < _REPRESENTATIVE_OUTLINE_K:
            out.append(cleaned)
    return out


def _strip_markdown_emphasis(text: str) -> str:
    return text.strip().strip("*").strip("_").strip()
