"""Markdown report assembly.

Pure templating: takes already-computed `Profile`s, `VibeCodingPool`,
and `Narratives`, returns a markdown string. No compute, no IO, no LLM
calls — those happen in aggregator.py and narrator.py respectively.
Keeping this layer thin makes it easy to restructure the report (move
sections, change wording) without touching the analysis logic.

Every numerical table in the output is sourced from a `Profile` field;
every prose paragraph is sourced from a `Narratives` field. The clean
split between "data" and "prose" is what makes the anti-hallucination
contract auditable: if a number appears in the prose, that's a bug.
"""

from datetime import datetime

from analyzer.aggregator import (
    PUBLISHER_ORDER,
    SOURCE_ORDER,
    FieldStats,
    Profile,
    VibeCodingPool,
)
from analyzer.deep_dive import CONTENT_TYPES, PublisherDeepDive
from analyzer.narrator import Narratives, PublisherDeepDiveNarratives


def render(
    publisher_profiles: dict[str, Profile],
    source_profiles: dict[str, Profile],
    vibe_pool: VibeCodingPool,
    narratives: Narratives,
    generated_at: datetime,
) -> str:
    parts: list[str] = []

    parts.append(f"# Content Analysis Report — vibe-coding & AI-assisted coding\n")
    parts.append(f"Generated: {generated_at.strftime('%Y-%m-%d %H:%M JST')}\n")
    parts.append(_corpus_summary(publisher_profiles, source_profiles, vibe_pool))

    parts.append("## 1. Title patterns\n")
    parts.append(_title_stats_table(publisher_profiles))
    parts.append(_sample_titles_block(publisher_profiles))
    parts.append(_narrative_block("Narrative", narratives.titles_overview))

    parts.append("## 2. Subtitle (H2) patterns\n")
    parts.append(_h2_stats_table(publisher_profiles))
    parts.append(_sample_h2s_block(publisher_profiles))
    parts.append(_narrative_block("Narrative", narratives.h2s_overview))

    parts.append("## 3. Content structure\n")
    parts.append(_structure_table(publisher_profiles))

    parts.append("## 4. Per-publisher voice\n")
    for name in PUBLISHER_ORDER:
        profile = publisher_profiles.get(name)
        if not profile:
            continue
        parts.append(_voice_section(name, profile, narratives.voice_per_publisher.get(name, "")))

    parts.append("## 5. Per-source breakdown\n")
    parts.append(
        "_Finer granularity than the publisher view above. Same metric definitions._\n"
    )
    parts.append(_source_table(source_profiles))

    parts.append("## 6. Vibe-coding subset deep-dive\n")
    parts.append(_vibe_pool_block(vibe_pool))
    parts.append(_narrative_block("Narrative", narratives.vibe_coding_themes))

    parts.append("## 7. What engineers can learn\n")
    parts.append(_narrative_block("Narrative", narratives.engineering_takeaways))

    parts.append("## 8. Disclaimers\n")
    parts.append(_disclaimers(publisher_profiles, source_profiles))

    return "\n".join(parts)


def render_publisher_report(
    publisher: str,
    profile: Profile,
    deep_dive: PublisherDeepDive,
    narratives: PublisherDeepDiveNarratives,
    generated_at: datetime,
) -> str:
    parts: list[str] = []

    slug = publisher.lower().replace(" ", "-")
    parts.append(f"# {publisher} — AI Coding Content Deep-Dive\n")
    parts.append(f"Generated: {generated_at.strftime('%Y-%m-%d %H:%M JST')}\n")
    parts.append(f"_Sources: {', '.join(profile.sources_included)} | Posts analysed: {profile.post_count}_\n")

    parts.append("## 1. Corpus overview\n")
    parts.append(_pub_overview_table(profile, deep_dive))

    parts.append("## 2. Documentation characteristics\n")
    parts.append(_content_type_table(deep_dive))
    parts.append(_title_pattern_table(deep_dive))
    parts.append(_content_type_samples_block(deep_dive))
    parts.append(_narrative_block("Analysis", narratives.doc_characteristics))

    parts.append("## 3. Content structure\n")
    parts.append(_pub_structure_table(profile))

    parts.append("## 4. Content flow & information architecture\n")
    parts.append(_section_sequences_block(deep_dive))
    parts.append(_h2_position_table(deep_dive))
    parts.append(_narrative_block("Analysis", narratives.content_flow))

    parts.append("## 5. Voice & tone\n")
    parts.append(_pub_voice_block(profile))
    parts.append(_narrative_block("Analysis", narratives.voice))

    parts.append("## 6. Technical themes & keyword landscape\n")
    parts.append(_tech_keywords_table(deep_dive))
    parts.append(_top_h2_table(deep_dive))
    parts.append(_narrative_block("Analysis", narratives.tech_themes))

    parts.append("## 7. What engineers can learn\n")
    parts.append(_narrative_block("Analysis", narratives.takeaways))

    return "\n".join(parts)


def _pub_overview_table(profile: Profile, deep_dive: PublisherDeepDive) -> str:
    vibe_pct = round(profile.vibe_coding_count / profile.post_count * 100) if profile.post_count else 0
    lines = [
        "| Metric | Value |",
        "|---|---|",
        f"| Total posts | {profile.post_count} |",
        f"| Vibe-coding related | {profile.vibe_coding_count} ({vibe_pct}%) |",
        f"| Sources | {', '.join(profile.sources_included)} |",
    ]
    lines.append("")
    return "\n".join(lines)


def _content_type_table(deep_dive: PublisherDeepDive) -> str:
    total = sum(deep_dive.content_type_counts.values()) or 1
    lines = ["### Content type distribution\n"]
    lines.append("| Type | Posts | Share |")
    lines.append("|---|---:|---:|")
    for t in CONTENT_TYPES:
        count = deep_dive.content_type_counts.get(t, 0)
        pct = round(count / total * 100)
        lines.append(f"| {t} | {count} | {pct}% |")
    lines.append("")
    return "\n".join(lines)


def _title_pattern_table(deep_dive: PublisherDeepDive) -> str:
    total = sum(deep_dive.title_pattern_counts.values()) or 1
    lines = ["### Title naming patterns\n"]
    lines.append("| Pattern | Posts | Share |")
    lines.append("|---|---:|---:|")
    for p in ["verb_phrase", "noun_phrase", "question"]:
        count = deep_dive.title_pattern_counts.get(p, 0)
        pct = round(count / total * 100)
        lines.append(f"| {p} | {count} | {pct}% |")
    lines.append("")
    return "\n".join(lines)


def _content_type_samples_block(deep_dive: PublisherDeepDive) -> str:
    lines = ["### Sample titles per content type\n"]
    for t in CONTENT_TYPES:
        titles = deep_dive.content_type_samples.get(t, [])
        if not titles:
            continue
        lines.append(f"**{t}:**\n")
        for title in titles:
            lines.append(f"- {title}")
        lines.append("")
    return "\n".join(lines)


def _pub_structure_table(profile: Profile) -> str:
    lines = ["### Numerical distributions\n"]
    lines.append("| Metric | mean | median | p25 | p75 | std |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    rows = [
        ("body word count", profile.body_word_count),
        ("title word count", profile.title_word_count),
        ("H2 count", profile.h2_count),
        ("code blocks", profile.code_block_count),
        ("code:total lines", profile.code_to_prose_ratio),
        ("links per 1k words", profile.link_density_per_1k_words),
        ("avg sentence words", profile.avg_sentence_words),
    ]
    for label, s in rows:
        lines.append(f"| {label} | {s.mean} | {s.median} | {s.p25} | {s.p75} | {s.std} |")
    lines.append("")
    return "\n".join(lines)


def _section_sequences_block(deep_dive: PublisherDeepDive) -> str:
    lines = ["### Most common document opening sequences (first 2-3 H2s)\n"]
    if not deep_dive.section_sequences:
        lines.append("_(no common sequences found)_\n")
    else:
        lines.append("| Sequence | Posts |")
        lines.append("|---|---:|")
        for seq, count in deep_dive.section_sequences:
            lines.append(f"| {seq} | {count} |")
    lines.append("")
    return "\n".join(lines)


def _h2_position_table(deep_dive: PublisherDeepDive) -> str:
    lines = ["### Top H2 phrases and their typical position\n"]
    lines.append("| H2 phrase | count | position |")
    lines.append("|---|---:|---|")
    for phrase, count in deep_dive.top_h2_phrases[:20]:
        pos = deep_dive.h2_position_map.get(phrase, "—")
        lines.append(f"| {phrase} | {count} | {pos} |")
    lines.append("")
    return "\n".join(lines)


def _pub_voice_block(profile: Profile) -> str:
    lines = []
    if profile.sample_opening_paragraphs:
        lines.append("**Sample opening paragraphs:**\n")
        for op in profile.sample_opening_paragraphs:
            collapsed = " ".join(op.split())
            lines.append(f"> {collapsed}\n")
            lines.append("")
    if profile.sample_titles:
        lines.append("**Sample titles:**\n")
        for t in profile.sample_titles:
            lines.append(f"- {t}")
        lines.append("")
    return "\n".join(lines)


def _tech_keywords_table(deep_dive: PublisherDeepDive) -> str:
    lines = ["### Top technical keywords (from titles + H2s)\n"]
    lines.append("| Keyword | Frequency |")
    lines.append("|---|---:|")
    for kw, count in deep_dive.top_tech_keywords:
        lines.append(f"| {kw} | {count} |")
    lines.append("")
    return "\n".join(lines)


def _top_h2_table(deep_dive: PublisherDeepDive) -> str:
    lines = ["### Top 30 H2 phrases\n"]
    lines.append("| H2 phrase | count |")
    lines.append("|---|---:|")
    for phrase, count in deep_dive.top_h2_phrases:
        lines.append(f"| {phrase} | {count} |")
    lines.append("")
    return "\n".join(lines)


def _corpus_summary(
    pubs: dict[str, Profile],
    srcs: dict[str, Profile],
    vibe: VibeCodingPool,
) -> str:
    lines = ["## Corpus summary\n"]
    lines.append("| Publisher | Posts | Vibe-coding posts | Sources rolled up |")
    lines.append("|---|---:|---:|---|")
    for name in PUBLISHER_ORDER:
        p = pubs.get(name)
        if not p:
            continue
        lines.append(
            f"| {name} | {p.post_count} | {p.vibe_coding_count} | "
            f"{', '.join(p.sources_included)} |"
        )
    total_posts = sum(p.post_count for p in pubs.values())
    lines.append(
        f"| **Total** | **{total_posts}** | **{vibe.post_count}** | — |"
    )
    lines.append("")
    return "\n".join(lines)


def _title_stats_table(profiles: dict[str, Profile]) -> str:
    lines = ["### Title length distributions (per publisher)\n"]
    lines.append("| Publisher | metric | mean | median | p25 | p75 | std | min | max |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for name in PUBLISHER_ORDER:
        p = profiles.get(name)
        if not p:
            continue
        lines.append(_stats_row(name, "char count", p.title_char_count))
        lines.append(_stats_row(name, "word count", p.title_word_count))
    lines.append("")
    return "\n".join(lines)


def _h2_stats_table(profiles: dict[str, Profile]) -> str:
    lines = ["### H2 count per post (per publisher)\n"]
    lines.append("| Publisher | mean | median | p25 | p75 | std | min | max |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name in PUBLISHER_ORDER:
        p = profiles.get(name)
        if not p:
            continue
        s = p.h2_count
        lines.append(
            f"| {name} | {s.mean} | {s.median} | {s.p25} | {s.p75} | "
            f"{s.std} | {s.min} | {s.max} |"
        )
    lines.append("")
    return "\n".join(lines)


def _structure_table(profiles: dict[str, Profile]) -> str:
    lines = ["### Body length, code ratio, link density (per publisher)\n"]
    lines.append("| Publisher | metric | mean | median | p25 | p75 | std |")
    lines.append("|---|---|---:|---:|---:|---:|---:|")
    for name in PUBLISHER_ORDER:
        p = profiles.get(name)
        if not p:
            continue
        lines.append(_stats_row_short(name, "body word count", p.body_word_count))
        lines.append(_stats_row_short(name, "code blocks", p.code_block_count))
        lines.append(_stats_row_short(name, "code:total lines", p.code_to_prose_ratio))
        lines.append(
            _stats_row_short(name, "links per 1k words", p.link_density_per_1k_words)
        )
        lines.append(_stats_row_short(name, "avg sentence words", p.avg_sentence_words))
    lines.append("")
    return "\n".join(lines)


def _source_table(profiles: dict[str, Profile]) -> str:
    lines = ["### Per-source key metrics\n"]
    lines.append("| Source | Posts | Vibe-coding | Title words (med) | Body words (med) | H2 (med) | Code:total (med) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for name in SOURCE_ORDER:
        p = profiles.get(name)
        if not p or p.post_count == 0:
            continue
        lines.append(
            f"| {name} | {p.post_count} | {p.vibe_coding_count} | "
            f"{p.title_word_count.median} | {p.body_word_count.median} | "
            f"{p.h2_count.median} | {p.code_to_prose_ratio.median} |"
        )
    lines.append("")
    return "\n".join(lines)


def _voice_section(name: str, profile: Profile, narrative: str) -> str:
    lines = [f"### {name}\n"]
    lines.append(f"_Sources rolled up: {', '.join(profile.sources_included)}_\n")
    lines.append(f"_Posts in scope: {profile.post_count}_\n")
    if profile.sample_opening_paragraphs:
        lines.append("**Sample opening paragraphs:**\n")
        for i, op in enumerate(profile.sample_opening_paragraphs, 1):
            collapsed = " ".join(op.split())
            lines.append(f"> {collapsed}\n")
            if i < len(profile.sample_opening_paragraphs):
                lines.append("")
    lines.append("\n**Narrative:**\n")
    lines.append(narrative or "_(no narrative available)_")
    lines.append("")
    return "\n".join(lines)


def _vibe_pool_block(vibe: VibeCodingPool) -> str:
    lines = [f"_Posts in vibe-coding subset: {vibe.post_count}_\n"]
    lines.append("**Per-publisher breakdown of vibe-coding subset:**\n")
    lines.append("| Publisher | Posts |")
    lines.append("|---|---:|")
    for name in PUBLISHER_ORDER:
        lines.append(f"| {name} | {vibe.publisher_breakdown.get(name, 0)} |")
    lines.append("")
    if vibe.top_h2_phrases:
        lines.append("**Top 20 recurring H2 phrases (lowercased):**\n")
        lines.append("| H2 phrase | count |")
        lines.append("|---|---:|")
        for phrase, count in vibe.top_h2_phrases:
            lines.append(f"| {phrase} | {count} |")
        lines.append("")
    if vibe.sample_titles:
        lines.append("**Sample titles from vibe-coding subset:**\n")
        for t in vibe.sample_titles:
            lines.append(f"- {t}")
        lines.append("")
    return "\n".join(lines)


def _disclaimers(
    pubs: dict[str, Profile],
    srcs: dict[str, Profile],
) -> str:
    lines = []
    lines.append(
        "- **No engagement data.** This corpus contains content only; we have "
        "no view counts, likes, citations, or downstream traffic data. "
        "Statements about 'what makes content engaging' are descriptive of "
        "what high-credibility publishers consistently do, not predictive of "
        "reception."
    )
    lines.append(
        "- **Genre coverage differs per publisher.** Anthropic spans both "
        "narrative blogs and reference docs; OpenAI is reference docs only "
        "(Codex); Google is blogs only (developers + opensource). Compare "
        "publisher voices with this in mind."
    )
    small = [name for name, p in pubs.items() if 0 < p.post_count < 20]
    if small:
        lines.append(
            f"- **Small-sample warning** for publisher buckets with fewer than "
            f"20 posts: {', '.join(small)}. Distributional statistics are "
            f"noisy at this N."
        )
    small_src = [name for name, p in srcs.items() if 0 < p.post_count < 20]
    if small_src:
        lines.append(
            f"- **Small-sample warning** for source buckets with fewer than 20 "
            f"posts: {', '.join(small_src)}."
        )
    lines.append(
        "- **Reproducibility.** Every numerical claim in this report is "
        "computed from per-post BlogFeatures in the sidecar `features.json`. "
        "Sampling uses a fixed random seed, so re-running on the same input "
        "produces identical numbers and identical samples."
    )
    lines.append("")
    return "\n".join(lines)


def _sample_titles_block(profiles: dict[str, Profile]) -> str:
    lines = ["### Sample titles (per publisher)\n"]
    for name in PUBLISHER_ORDER:
        p = profiles.get(name)
        if not p or not p.sample_titles:
            continue
        lines.append(f"**{name}:**\n")
        for t in p.sample_titles:
            lines.append(f"- {t}")
        lines.append("")
    return "\n".join(lines)


def _sample_h2s_block(profiles: dict[str, Profile]) -> str:
    lines = ["### Sample H2s (per publisher, up to 30 random)\n"]
    for name in PUBLISHER_ORDER:
        p = profiles.get(name)
        if not p or not p.sample_h2s:
            continue
        lines.append(f"**{name}:**\n")
        for h in p.sample_h2s:
            lines.append(f"- {h}")
        lines.append("")
    return "\n".join(lines)


def _narrative_block(label: str, narrative: str) -> str:
    text = narrative or "_(no narrative available)_"
    return f"### {label}\n\n{text}\n"


def _stats_row(name: str, metric: str, s: FieldStats) -> str:
    return (
        f"| {name} | {metric} | {s.mean} | {s.median} | {s.p25} | {s.p75} | "
        f"{s.std} | {s.min} | {s.max} |"
    )


def _stats_row_short(name: str, metric: str, s: FieldStats) -> str:
    return (
        f"| {name} | {metric} | {s.mean} | {s.median} | {s.p25} | {s.p75} | {s.std} |"
    )
