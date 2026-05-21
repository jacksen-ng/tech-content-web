"""Per-post structural feature extraction.

`extract(post: RawPost) -> BlogFeatures` is pure deterministic Python.
No LLM, no IO. Every field on the returned dataclass is reproducible
from `post` alone, so any number that later appears in the report can
be traced back to a single source-of-truth computation here.

This is the linchpin of the anti-hallucination contract documented in
CLAUDE.md §5 / §12.4: narrator.py is allowed to write prose about the
content, but every numerical claim in the report must originate from a
BlogFeatures field. If a needed metric is missing, add it here rather
than letting the narrator estimate it.

Heuristics are intentionally simple:
- H2 detection: lines starting with `## ` (single space)
- Code block detection: triple-backtick fence pairs
- Section length: words between consecutive `## ` boundaries
- Sentence split: rough split on `. ` / `! ` / `? ` (whitespace required
  to avoid splitting on abbreviations like "e.g." mid-word)
- Opening paragraph: first non-blockquote paragraph after the source
  header that scraper.sources.base.wrap_with_source_header prepends

Simple heuristics are accepted because the resulting numbers are
distributional inputs, not point-of-truth measurements — aggregator.py
turns them into per-bucket means/medians, and a few percent of
mis-classification at the extractor level washes out.
"""

import re
from dataclasses import dataclass, field

from scraper.sources.base import RawPost

_CONTENT_TYPE_RULES: list[tuple[str, set[str]]] = [
    ("tutorial", {"how to", "getting started", "quickstart", "walkthrough", "tutorial", "step by step"}),
    ("reference", {"api", "parameters", "configuration", "reference", "syntax", "changelog", "glossary", "commands", "cli", "sdk", "specification"}),
    ("announcement", {"introducing", "announcing", "now available", "we're launching", "today we", "new in", "release notes"}),
    ("case_study", {"how we", "lessons", "refactoring", "case study", "in production", "real-world", "lessons learned"}),
    ("research", {"paper", "study", "evaluation", "benchmark", "findings", "experiment", "results show"}),
]

_VERB_STARTERS = {
    "build", "use", "create", "deploy", "configure", "run", "set", "get", "add",
    "connect", "extend", "customize", "manage", "integrate", "implement", "install",
    "enable", "define", "write", "make", "start", "understand", "explore", "migrate",
    "upgrade", "debug", "test", "monitor", "scale", "optimize", "reduce", "improve",
    "raise", "supercharge", "equip", "securing", "achieve", "stream",
}

VIBE_CODING_KEYWORDS = {
    "claude code",
    "cursor",
    "copilot",
    "codex",
    "ai-assisted",
    "ai assistance",
    "ai-assisted coding",
    "agent",
    "agentic",
    "vibe coding",
    "skill",
    "harness",
    "tool use",
    "tool-use",
    "mcp",
    "agent loop",
    "code generation",
    "llm coding",
    "coding assistant",
    "pair programming",
}

_H2_RE = re.compile(r"^## +(.+?)\s*$", re.MULTILINE)
_FENCE_RE = re.compile(r"^```", re.MULTILINE)
_LINK_RE = re.compile(r"\[[^\]]+\]\([^)]+\)")
_SENTENCE_SPLIT_RE = re.compile(r"[.!?]\s+")
_BLOCKQUOTE_LINE_RE = re.compile(r"^>")
_WORD_RE = re.compile(r"\S+")


@dataclass
class BlogFeatures:
    source: str
    slug: str
    url: str
    title: str
    title_char_count: int
    title_word_count: int
    body_char_count: int
    body_word_count: int
    h2_count: int
    h2_texts: list[str]
    section_lengths_words: list[int]
    code_block_count: int
    code_to_prose_ratio: float
    link_count: int
    link_density_per_1k_words: float
    avg_sentence_words: float
    opening_paragraph: str
    is_vibe_coding: bool
    content_type: str
    title_pattern: str


def extract(post: RawPost) -> BlogFeatures:
    body = post.body_md or ""
    title = post.title or ""

    h2_texts = [m.group(1).strip() for m in _H2_RE.finditer(body)]

    fence_count = len(_FENCE_RE.findall(body))
    code_block_count = fence_count // 2

    code_lines, prose_lines = _split_code_and_prose_lines(body)
    total_lines = code_lines + prose_lines
    code_to_prose_ratio = code_lines / total_lines if total_lines else 0.0

    section_lengths_words = _section_lengths_words(body)
    body_word_count = sum(1 for _ in _WORD_RE.finditer(body))
    avg_sentence_words = _avg_sentence_words(body)
    link_count = len(_LINK_RE.findall(body))
    link_density = (link_count / body_word_count * 1000) if body_word_count else 0.0
    opening = _opening_paragraph(body)

    slug = post.slug or _slug_fallback(post.url)
    is_vibe = _classify_vibe_coding(title, body)

    return BlogFeatures(
        source=post.source,
        slug=slug,
        url=post.url,
        title=title,
        title_char_count=len(title),
        title_word_count=sum(1 for _ in _WORD_RE.finditer(title)),
        body_char_count=len(body),
        body_word_count=body_word_count,
        h2_count=len(h2_texts),
        h2_texts=h2_texts,
        section_lengths_words=section_lengths_words,
        code_block_count=code_block_count,
        code_to_prose_ratio=round(code_to_prose_ratio, 4),
        link_count=link_count,
        link_density_per_1k_words=round(link_density, 2),
        avg_sentence_words=round(avg_sentence_words, 2),
        opening_paragraph=opening,
        is_vibe_coding=is_vibe,
        content_type=_classify_content_type(title, body),
        title_pattern=_classify_title_pattern(title),
    )


def _split_code_and_prose_lines(body: str) -> tuple[int, int]:
    code_lines = 0
    prose_lines = 0
    in_fence = False
    for line in body.splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            code_lines += 1
        elif line.strip():
            prose_lines += 1
    return code_lines, prose_lines


def _section_lengths_words(body: str) -> list[int]:
    parts = _H2_RE.split(body)
    if len(parts) <= 1:
        return []
    section_bodies = parts[2::2]
    return [sum(1 for _ in _WORD_RE.finditer(s)) for s in section_bodies]


def _avg_sentence_words(body: str) -> float:
    prose = _strip_code_fences(body)
    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(prose) if s.strip()]
    if not sentences:
        return 0.0
    word_counts = [sum(1 for _ in _WORD_RE.finditer(s)) for s in sentences]
    return sum(word_counts) / len(word_counts)


def _strip_code_fences(body: str) -> str:
    out = []
    in_fence = False
    for line in body.splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def _opening_paragraph(body: str) -> str:
    paragraphs = body.split("\n\n")
    for p in paragraphs:
        stripped = p.strip()
        if not stripped:
            continue
        non_quote_lines = [
            line for line in stripped.splitlines()
            if not _BLOCKQUOTE_LINE_RE.match(line.strip())
        ]
        candidate = "\n".join(non_quote_lines).strip()
        if not candidate:
            continue
        if candidate.startswith("#"):
            continue
        if candidate.startswith("```"):
            continue
        if len(_LINK_RE.sub("", candidate).strip()) < 20:
            continue
        if _is_nav_list(candidate):
            continue
        return candidate[:1000]
    return ""


def _is_nav_list(candidate: str) -> bool:
    lines = [l for l in candidate.splitlines() if l.strip()]
    if not lines:
        return False
    bullet_lines = sum(1 for l in lines if l.strip().startswith("*"))
    return len(lines) <= 5 and bullet_lines / len(lines) >= 0.5


def _classify_content_type(title: str, body: str) -> str:
    haystack = (title + " " + body[:500]).lower()
    for type_name, keywords in _CONTENT_TYPE_RULES:
        if any(kw in haystack for kw in keywords):
            return type_name
    return "other"


def _classify_title_pattern(title: str) -> str:
    t = title.strip()
    if t.endswith("?"):
        return "question"
    lower = t.lower()
    if lower.startswith(("how ", "what ", "why ", "when ", "is ", "are ", "can ", "should ")):
        return "question"
    first_word = lower.split()[0] if lower.split() else ""
    if first_word in _VERB_STARTERS or first_word.endswith("ing"):
        return "verb_phrase"
    return "noun_phrase"


def _classify_vibe_coding(title: str, body: str) -> bool:
    haystack = (title + " " + body[:1000]).lower()
    return any(kw in haystack for kw in VIBE_CODING_KEYWORDS)


def _slug_fallback(url: str) -> str:
    return url.rstrip("/").rsplit("/", 1)[-1] or "index"
