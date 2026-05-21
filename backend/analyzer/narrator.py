"""Gemini-backed narrative generation for the analyzer report.

The narrator is **only allowed to write descriptive prose**. Every
numerical claim that appears in the final report must originate from a
computed BlogFeatures field (per CLAUDE.md §5 / §12.4 anti-hallucination
rule). Every prompt below ends with an explicit directive against
inventing statistics — if the model violates it, that's a prompt bug
and the relevant Narratives section should be regenerated, not silently
accepted.

Patterned after `ai-news/src/summarizer.py`: same SDK, same model
default, same silent-fail-with-empty-string contract so a single
narrative section's failure does not block the report. Failures are
logged at warning level for follow-up.
"""

import logging
from dataclasses import dataclass

from agents.providers import LLMProvider, Message, TextPart
from agents.providers.gemini import GeminiProvider
from analyzer.aggregator import Profile, VibeCodingPool
from analyzer.deep_dive import PublisherDeepDive
from core.config import settings

log = logging.getLogger(__name__)

MODEL = "gemini-2.5-flash-lite"

ANTI_HALLUCINATION = (
    "\n\n---\n\n"
    "Instructions for your response: Do NOT invent or estimate statistics. "
    "Do NOT say things like 'X% of posts' or 'the average title is N words'. "
    "All numbers in the report come from a separate computation; your job is "
    "qualitative description only. If you cannot tell a pattern from the samples "
    "shown, say so explicitly. Write in plain prose paragraphs, no headers, no "
    "bullet points."
)


@dataclass
class PublisherDeepDiveNarratives:
    doc_characteristics: str
    content_flow: str
    voice: str
    tech_themes: str
    takeaways: str


@dataclass
class Narratives:
    titles_overview: str
    h2s_overview: str
    voice_per_publisher: dict[str, str]
    vibe_coding_themes: str
    engineering_takeaways: str


def generate_all(
    publisher_profiles: dict[str, Profile],
    vibe_pool: VibeCodingPool,
) -> Narratives:
    provider = _provider()
    if provider is None:
        empty = "(narrative not generated — GEMINI_API_KEY not configured)"
        return Narratives(
            titles_overview=empty,
            h2s_overview=empty,
            voice_per_publisher={p: empty for p in publisher_profiles},
            vibe_coding_themes=empty,
            engineering_takeaways=empty,
        )

    titles_overview = _narrate(provider, _prompt_titles(publisher_profiles))
    h2s_overview = _narrate(provider, _prompt_h2s(publisher_profiles))
    voice = {
        name: _narrate(provider, _prompt_voice(name, profile))
        for name, profile in publisher_profiles.items()
    }
    themes = _narrate(provider, _prompt_themes(vibe_pool))
    takeaways = _narrate(
        provider,
        _prompt_takeaways(publisher_profiles, vibe_pool, voice, themes),
    )

    return Narratives(
        titles_overview=titles_overview,
        h2s_overview=h2s_overview,
        voice_per_publisher=voice,
        vibe_coding_themes=themes,
        engineering_takeaways=takeaways,
    )


def _provider() -> LLMProvider | None:
    if not settings.GEMINI_API_KEY:
        log.warning("GEMINI_API_KEY not set; narrator will return empty strings")
        return None
    return GeminiProvider(api_key=settings.GEMINI_API_KEY, model=MODEL)


def _narrate(provider: LLMProvider, prompt: str) -> str:
    try:
        step = provider.generate(
            messages=[Message(role="user", parts=[TextPart(text=prompt)])],
            system="",
            tools=None,
            temperature=0.7,
        )
        return step.text.strip()
    except Exception as exc:
        log.warning(f"gemini call failed: {exc}")
        return "(narrative not generated — Gemini call failed)"


def _prompt_titles(profiles: dict[str, Profile]) -> str:
    sections = []
    for name, p in profiles.items():
        bullets = "\n".join(f"- {t}" for t in p.sample_titles) or "(no titles)"
        sections.append(f"### {name}\n{bullets}")
    samples = "\n\n".join(sections)
    return (
        "You are analyzing technical-blog title-naming patterns across three "
        "major AI publishers (Anthropic, OpenAI, Google).\n\n"
        "Below are sample titles from each publisher's content. Describe the "
        "naming formulas you observe per publisher (e.g. do they lean on "
        "imperative verbs, declarative claims, gerunds, noun phrases, "
        "questions, version numbers, product names?), and call out where the "
        "publishers visibly differ.\n\n"
        f"{samples}"
        + ANTI_HALLUCINATION
    )


def _prompt_h2s(profiles: dict[str, Profile]) -> str:
    sections = []
    for name, p in profiles.items():
        bullets = "\n".join(f"- {h}" for h in p.sample_h2s) or "(no H2s)"
        sections.append(f"### {name}\n{bullets}")
    samples = "\n\n".join(sections)
    return (
        "You are analyzing the H2 (section heading) phrasing patterns across "
        "three major AI publishers' technical writing.\n\n"
        "Below are sample H2 headings from each publisher. Describe the "
        "phrasing conventions per publisher (e.g. literal/descriptive vs "
        "rhetorical, imperative vs noun-phrase, length, presence of "
        "version/product names, recurring section archetypes such as "
        "'Background', 'Results', 'Limitations').\n\n"
        f"{samples}"
        + ANTI_HALLUCINATION
    )


def _prompt_voice(publisher: str, profile: Profile) -> str:
    openings = (
        "\n\n---\n\n".join(profile.sample_opening_paragraphs)
        if profile.sample_opening_paragraphs
        else "(no sample openings)"
    )
    titles = (
        "\n".join(f"- {t}" for t in profile.sample_titles)
        if profile.sample_titles
        else "(no titles)"
    )
    sources_note = f"(Sources rolled up into this publisher: {', '.join(profile.sources_included)})"
    return (
        f"You are analyzing the voice and tone of {publisher}'s technical writing.\n\n"
        f"{sources_note}\n\n"
        "Below are sample titles and three sample opening paragraphs. Describe "
        "the voice (formal vs casual, first-person vs third, use of jargon, "
        "stance toward the reader), the rhetorical moves the openings use to "
        "hook the reader, and what kind of reader the writing seems aimed at.\n\n"
        f"Sample titles:\n{titles}\n\n"
        f"Sample opening paragraphs:\n\n{openings}"
        + ANTI_HALLUCINATION
    )


def _prompt_themes(pool: VibeCodingPool) -> str:
    top = (
        "\n".join(f"- {phrase} ({count})" for phrase, count in pool.top_h2_phrases)
        if pool.top_h2_phrases
        else "(no recurring H2 phrases)"
    )
    titles = (
        "\n".join(f"- {t}" for t in pool.sample_titles)
        if pool.sample_titles
        else "(no titles)"
    )
    h2s = (
        "\n".join(f"- {h}" for h in pool.sample_h2s)
        if pool.sample_h2s
        else "(no H2s)"
    )
    return (
        "You are summarizing the engineering themes present in the subset of "
        "content that focuses on AI-assisted coding / vibe coding / agentic "
        "engineering (Claude Code, Cursor, Copilot, Codex, agents, skills, "
        "harnesses, etc.).\n\n"
        f"Most-frequent H2 phrases in this subset (with raw counts shown for "
        f"your context only — do not quote these counts in your prose):\n{top}\n\n"
        f"Sample titles from the subset:\n{titles}\n\n"
        f"Sample H2s from the subset:\n{h2s}\n\n"
        "Describe the recurring engineering themes (e.g. tool design, agent "
        "loop design, evaluation harnesses, prompt patterns, skills/context "
        "management), how technical the writing gets, and which themes appear "
        "across multiple publishers vs unique to one."
        + ANTI_HALLUCINATION
    )


def generate_publisher_deep_dive(
    publisher: str,
    profile: Profile,
    deep_dive: PublisherDeepDive,
) -> PublisherDeepDiveNarratives:
    provider = _provider()
    empty = "(narrative not generated — GEMINI_API_KEY not configured)"
    if provider is None:
        return PublisherDeepDiveNarratives(
            doc_characteristics=empty,
            content_flow=empty,
            voice=empty,
            tech_themes=empty,
            takeaways=empty,
        )

    doc_char = _narrate(provider, _prompt_dd_doc_characteristics(publisher, profile, deep_dive))
    flow = _narrate(provider, _prompt_dd_content_flow(publisher, deep_dive))
    voice_narr = _narrate(provider, _prompt_voice(publisher, profile))
    tech = _narrate(provider, _prompt_dd_tech_themes(publisher, deep_dive))
    takes = _narrate(provider, _prompt_dd_takeaways(publisher, doc_char, flow, voice_narr, tech))

    return PublisherDeepDiveNarratives(
        doc_characteristics=doc_char,
        content_flow=flow,
        voice=voice_narr,
        tech_themes=tech,
        takeaways=takes,
    )


def _prompt_dd_doc_characteristics(
    publisher: str,
    profile: Profile,
    deep_dive: PublisherDeepDive,
) -> str:
    type_lines = "\n".join(
        f"- {t}: {deep_dive.content_type_counts.get(t, 0)} posts"
        for t in ["tutorial", "reference", "announcement", "case_study", "research", "other"]
    )
    pattern_lines = "\n".join(
        f"- {p}: {deep_dive.title_pattern_counts.get(p, 0)} posts"
        for p in ["verb_phrase", "noun_phrase", "question"]
    )
    type_samples = []
    for t, titles in deep_dive.content_type_samples.items():
        if titles:
            type_samples.append(f"**{t}**: " + ", ".join(f'"{x}"' for x in titles[:3]))
    return (
        f"You are analyzing the documentation characteristics of {publisher}'s "
        "technical content about AI coding.\n\n"
        f"Content type distribution (counts shown for context only):\n{type_lines}\n\n"
        f"Title naming pattern distribution:\n{pattern_lines}\n\n"
        f"Sample titles per content type:\n" + "\n".join(type_samples) + "\n\n"
        "Describe what mix of content types this publisher produces, how the content "
        "types reflect their editorial strategy, and what the title naming patterns "
        "reveal about their intended audience and communication style."
        + ANTI_HALLUCINATION
    )


def _prompt_dd_content_flow(publisher: str, deep_dive: PublisherDeepDive) -> str:
    h2_lines = "\n".join(
        f"- \"{phrase}\" (position: {deep_dive.h2_position_map.get(phrase, 'n/a')})"
        for phrase, _ in deep_dive.top_h2_phrases[:20]
    )
    seq_lines = "\n".join(
        f"- {seq} (appears in {count} posts)"
        for seq, count in deep_dive.section_sequences[:8]
    ) or "(no common sequences found)"
    return (
        f"You are analyzing the content flow and information architecture of "
        f"{publisher}'s technical documentation.\n\n"
        f"Most frequent H2 section headings (with typical position — early/middle/late "
        f"in the document):\n{h2_lines}\n\n"
        f"Most common document opening sequences (first 2-3 H2 headings in order):\n"
        f"{seq_lines}\n\n"
        "Describe the information architecture this publisher uses: how do their "
        "documents typically open, what comes in the middle, how do they close? "
        "What does the section ordering reveal about their assumptions about the "
        "reader's knowledge and goals? Are there recurring document 'templates' "
        "or skeletons visible in the sequences?"
        + ANTI_HALLUCINATION
    )


def _prompt_dd_tech_themes(publisher: str, deep_dive: PublisherDeepDive) -> str:
    kw_lines = "\n".join(
        f"- {kw}" for kw, _ in deep_dive.top_tech_keywords
    ) or "(no keywords extracted)"
    h2_lines = "\n".join(
        f"- {phrase}" for phrase, _ in deep_dive.top_h2_phrases[:15]
    )
    return (
        f"You are identifying the topical focus and technical themes of "
        f"{publisher}'s AI coding content.\n\n"
        f"Top technical keywords extracted from titles and H2 headings:\n{kw_lines}\n\n"
        f"Most frequent H2 section headings:\n{h2_lines}\n\n"
        "Describe the dominant technical themes: what concepts, tools, workflows, "
        "or engineering challenges does this publisher focus on? Which themes are "
        "central (appear across many posts) vs. niche (appear in only a few)? "
        "What does this keyword landscape tell us about the publisher's technical "
        "worldview and target engineering audience?"
        + ANTI_HALLUCINATION
    )


def _prompt_dd_takeaways(
    publisher: str,
    doc_char: str,
    flow: str,
    voice: str,
    tech: str,
) -> str:
    return (
        f"You are writing the 'What engineers can learn from {publisher}' section "
        "of a deep-dive analysis report.\n\n"
        "Below are four analyses of this publisher's content:\n\n"
        f"### Documentation characteristics\n{doc_char}\n\n"
        f"### Content flow and information architecture\n{flow}\n\n"
        f"### Voice and tone\n{voice}\n\n"
        f"### Technical themes\n{tech}\n\n"
        "Synthesize 4 to 5 concrete, actionable lessons that an engineer writing "
        "AI coding technical content could take from this publisher's approach. "
        "Be specific — name the pattern and explain why it works. Avoid generic "
        "advice like 'be clear' or 'use examples'."
        + ANTI_HALLUCINATION
    )


def _prompt_takeaways(
    profiles: dict[str, Profile],
    pool: VibeCodingPool,
    voice: dict[str, str],
    themes: str,
) -> str:
    voice_block = "\n\n".join(
        f"### {name} voice\n{voice[name]}" for name in profiles if voice.get(name)
    )
    return (
        "You are writing the closing 'What engineers can learn' section of an "
        "analysis report on technical content about AI-assisted coding.\n\n"
        "Below is your earlier analysis of each publisher's voice plus the "
        "vibe-coding themes summary. Synthesize 4 to 6 concrete, actionable "
        "lessons that an engineer who wants to write better AI-coding "
        "technical content could take away. Be specific (e.g. 'open with a "
        "concrete failure mode, then resolve it' rather than 'be engaging'). "
        "Cite which publisher exemplifies each lesson where the contrast is "
        "instructive.\n\n"
        f"{voice_block}\n\n"
        f"### Vibe-coding themes summary\n{themes}"
        + ANTI_HALLUCINATION
    )
