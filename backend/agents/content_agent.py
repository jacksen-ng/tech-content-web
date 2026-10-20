"""Article-generation agent.

Two entry points share most of the prompt-assembly machinery:

- `process_topic` — advice-only output. Used by the dispatcher when the
  conversation is still in the exploration phase. Returns a casual
  reply (3 title proposals, outline, reader hooks, code example
  suggestions). One Gemini call.
- `generate_article` — full Markdown draft. Used once intent is locked
  in (explicit draft mode, or optimize mode in late turns). One Gemini
  call.

Composition order of the system prompt is intentional:
profile (user identity) → tone (level-specific writing voice) →
publisher (structural averages + outlines) → evidence (grounded facts)
→ tool_facts (authoritative vendor/name table) → style (richer pattern
signals from StyleAgent) → playbook (per-publisher article shape) →
engagement (qualitative levers) → related (top-3 article structure
context). Facts-first / structure-second is the §12.4 anti-hallucination
posture: lock the names, then apply the voice.
"""

import logging
import re

from agents.analysis_agent import AnalysisAgent, PublisherStats
from agents.article_structure import build_related_article_context
from agents.contracts import EvidencePack, FactItem, StyleProfile
from agents.prompts import (
    CONTENT_ADVICE_SYSTEM_PROMPT,
    CONTENT_ADVICE_USER_TEMPLATE,
    CONTENT_GENERATION_SYSTEM_PROMPT,
    CONTENT_GENERATION_USER_TEMPLATE,
    CONTENT_GENERATION_USER_TEMPLATE_CONCISE,
    CONCISE_ARTICLE_RULES,
    ENGAGEMENT_LEVERS_BLOCK,
    ENGAGEMENT_LEVERS_BLOCK_CONCISE,
    EVIDENCE_BLOCK_TEMPLATE,
    EVIDENCE_EMPTY_FACTS,
    EVIDENCE_RECENCY_FRESH,
    EVIDENCE_RECENCY_HEDGE,
    PLAYBOOK_BY_PUBLISHER,
    PRACTICE_INFO_RULES,
    UNVERIFIED_NOTICE,
    PUBLISHER_BLOCK_TEMPLATE,
    STYLE_BLOCK_TEMPLATE,
)
from agents.profile_prompt import build_profile_block, build_tone_block
from agents.tool_facts import build_tool_facts_block
from agents.providers import LLMProvider, Message, TextPart
from analyzer.extractor import _CONTENT_TYPE_RULES
from library.index import LibraryIndex, PostDetailRecord
from library.publishers import all_publishers, display_name_for, is_valid_publisher
from library.search import score_by_title

log = logging.getLogger(__name__)

_RELATED_FETCH_LIMIT = 3
_RELATED_SCAN_LIMIT = 80


class ContentAgent:
    def __init__(
        self,
        analysis: AnalysisAgent,
        library_index: LibraryIndex | None = None,
    ) -> None:
        self._analysis = analysis
        self._library = library_index

    def generate_article(
        self,
        provider: LLMProvider,
        topic: str,
        publisher: str | None,
        outline: str | None = None,
        target_audience: str | None = None,
        angle: str | None = None,
        evidence: EvidencePack | None = None,
        style: StyleProfile | None = None,
        user_profile: dict | None = None,
        article_brief: dict | None = None,
        source_content: str | None = None,
        revision_feedback: str | None = None,
        practice_guard: bool = False,
        concise: bool = False,
    ) -> str:
        stats = self._analysis.get_publisher_stats(publisher) if publisher else None
        publisher_display = display_name_for(publisher) if publisher else "業界横断"
        related = self._fetch_top_related_details(topic, publisher)

        avg_title_chars, avg_h2_count, avg_code_blocks, avg_body_chars = _resolve_metrics(
            style, stats
        )

        system_prompt = CONTENT_GENERATION_SYSTEM_PROMPT.format(
            profile_block=build_profile_block(user_profile),
            tone_block=build_tone_block(user_profile),
            publisher_block=_publisher_block(stats, publisher_display, style),
            evidence_block=_evidence_block(evidence),
            tool_facts_block=build_tool_facts_block(),
            style_block=_style_block(style, topic),
            playbook_block=_playbook_block(publisher),
            engagement_block=ENGAGEMENT_LEVERS_BLOCK_CONCISE if concise else ENGAGEMENT_LEVERS_BLOCK,
            related_block=build_related_article_context(related),
            avg_title_chars=avg_title_chars,
            avg_h2_count=avg_h2_count,
            avg_code_blocks=avg_code_blocks,
            avg_body_chars=avg_body_chars,
        )
        user_template = CONTENT_GENERATION_USER_TEMPLATE_CONCISE if concise else CONTENT_GENERATION_USER_TEMPLATE
        user_prompt = user_template.format(
            publisher_display=publisher_display,
            topic=topic,
            audience_info=f"\n対象読者: {target_audience}" if target_audience else "",
            angle_info=f"\n記事の切り口: {angle}" if angle else "",
            brief_info=_brief_block(article_brief),
            source_content=_source_content_block(source_content),
            revision_feedback=_revision_feedback_block(revision_feedback),
            outline_info=f"\n構成案:\n{outline}" if outline else "",
        )
        if practice_guard:
            system_prompt += PRACTICE_INFO_RULES
            user_prompt += PRACTICE_INFO_RULES
        if concise:
            system_prompt += CONCISE_ARTICLE_RULES
            user_prompt += CONCISE_ARTICLE_RULES

        log.info(
            f"content_agent generating: provider={provider.name} topic='{topic[:60]}' "
            f"publisher={publisher} evidence_facts={len(evidence.facts) if evidence else 0} "
            f"style={'yes' if style else 'no'} "
            f"related={len(related)} "
            f"profile={'yes' if user_profile else 'no'}"
        )
        step = provider.generate(
            messages=[Message(role="user", parts=[TextPart(text=user_prompt)])],
            system=system_prompt,
            tools=None,
            temperature=0.7,
        )
        text = step.text.strip()
        if concise and not has_procedure_block(text):
            text = strip_unverified_notice(text)
        elif practice_guard and not str((article_brief or {}).get("verification_method") or "").strip():
            text = ensure_unverified_notice(text)
        return text

    def process_topic(
        self,
        provider: LLMProvider,
        topic: str,
        publisher: str | None,
        target_audience: str | None = None,
        evidence: EvidencePack | None = None,
        style: StyleProfile | None = None,
        user_profile: dict | None = None,
    ) -> str:
        stats = self._analysis.get_publisher_stats(publisher) if publisher else None
        publisher_display = display_name_for(publisher) if publisher else "業界横断"
        related = self._fetch_top_related_details(topic, publisher)

        system_prompt = CONTENT_ADVICE_SYSTEM_PROMPT.format(
            profile_block=build_profile_block(user_profile),
            tone_block=build_tone_block(user_profile),
            publisher_block=_publisher_block(stats, publisher_display, style),
            evidence_block=_evidence_block(evidence),
            tool_facts_block=build_tool_facts_block(),
            style_block=_style_block(style, topic),
            playbook_block=_playbook_block(publisher),
            engagement_block=ENGAGEMENT_LEVERS_BLOCK,
            related_block=build_related_article_context(related),
        )
        user_prompt = CONTENT_ADVICE_USER_TEMPLATE.format(
            publisher_display=publisher_display,
            topic=topic,
            audience_info=f"\n対象読者: {target_audience}" if target_audience else "",
        )

        log.info(
            f"content_agent advice: provider={provider.name} topic='{topic[:60]}' "
            f"publisher={publisher} related={len(related)} "
            f"profile={'yes' if user_profile else 'no'}"
        )
        step = provider.generate(
            messages=[Message(role="user", parts=[TextPart(text=user_prompt)])],
            system=system_prompt,
            tools=None,
            temperature=0.7,
        )
        return step.text.strip()

    def _fetch_top_related_details(
        self,
        topic: str,
        publisher: str | None,
    ) -> list[PostDetailRecord]:
        if self._library is None:
            return []
        if publisher and not is_valid_publisher(publisher):
            publisher = None
        self._library.ensure_loaded()
        publishers_to_scan = [publisher] if publisher else list(all_publishers())
        scored: list[tuple[int, object]] = []
        for pub in publishers_to_scan:
            posts, _ = self._library.posts_for_publisher(pub, limit=_RELATED_SCAN_LIMIT, offset=0)
            scored.extend(score_by_title(topic, posts))
        scored.sort(key=lambda x: x[0], reverse=True)
        out: list[PostDetailRecord] = []
        for _score, rec in scored[:_RELATED_FETCH_LIMIT]:
            detail = self._library.post_detail(rec.source, rec.slug)
            if detail is not None:
                out.append(detail)
        return out


def _resolve_metrics(
    style: StyleProfile | None, stats: PublisherStats | None
) -> tuple[int, float, float, int]:
    if style is not None and style.post_count > 0:
        return (
            style.avg_title_chars,
            style.avg_h2_count,
            style.avg_code_blocks,
            style.avg_body_chars,
        )
    if stats is not None and stats.post_count > 0:
        return (
            stats.avg_title_chars,
            stats.avg_h2_count,
            stats.avg_code_blocks,
            stats.avg_body_chars,
        )
    return 0, 0.0, 0.0, 0


def _publisher_block(
    stats: PublisherStats | None,
    publisher_display: str,
    style: StyleProfile | None,
) -> str:
    if style is not None and style.post_count > 0:
        outlines = _format_outlines(style.representative_outlines)
        return PUBLISHER_BLOCK_TEMPLATE.format(
            publisher_display=publisher_display,
            avg_title_chars=style.avg_title_chars,
            avg_h2_count=style.avg_h2_count,
            avg_code_blocks=style.avg_code_blocks,
            avg_body_chars=style.avg_body_chars,
            representative_outlines=outlines,
        )
    if stats is None or stats.post_count == 0:
        return ""
    outlines = _format_outlines(stats.representative_outlines)
    return PUBLISHER_BLOCK_TEMPLATE.format(
        publisher_display=publisher_display,
        avg_title_chars=stats.avg_title_chars,
        avg_h2_count=stats.avg_h2_count,
        avg_code_blocks=stats.avg_code_blocks,
        avg_body_chars=stats.avg_body_chars,
        representative_outlines=outlines,
    )


def _playbook_block(publisher: str | None) -> str:
    if not publisher:
        return ""
    return PLAYBOOK_BY_PUBLISHER.get(publisher, "")


def _evidence_block(evidence: EvidencePack | None) -> str:
    if evidence is None:
        return ""
    if not evidence.facts:
        facts_block = EVIDENCE_EMPTY_FACTS
    else:
        facts_block = "\n".join(_format_fact(f) for f in evidence.facts)
    recency_note = (
        EVIDENCE_RECENCY_FRESH if evidence.has_recent_evidence else EVIDENCE_RECENCY_HEDGE
    )
    return EVIDENCE_BLOCK_TEMPLATE.format(
        facts_block=facts_block,
        recency_note=recency_note,
    )


def _format_fact(fact: FactItem) -> str:
    date_str = fact.published_at or "日付不明"
    return (
        f"- [{fact.availability}/{fact.availability_confidence:.1f}] {fact.claim}\n"
        f"  出典: {fact.source_title}（{fact.publisher}, {date_str}） {fact.source_url}"
    )


def _style_block(style: StyleProfile | None, topic: str) -> str:
    if style is None or style.post_count == 0:
        return ""
    title_pattern_top = _top_key(style.title_pattern_counts) or "（データなし）"
    top_early_h2s = ", ".join(
        phrase for phrase, _count in style.top_h2_phrases[:5]
    ) or "（データなし）"
    section_sequence_top = " → ".join(
        style.section_sequences[0][0]
    ) if style.section_sequences else "（データなし）"

    inferred = _infer_content_type(topic)
    content_type_count = style.content_type_counts.get(inferred, 0)

    return STYLE_BLOCK_TEMPLATE.format(
        title_pattern_top=title_pattern_top,
        top_early_h2s=top_early_h2s,
        section_sequence_top=section_sequence_top,
        inferred_content_type=inferred,
        content_type_count=content_type_count,
    )


def _top_key(counts: dict[str, int]) -> str | None:
    if not counts:
        return None
    return max(counts.items(), key=lambda kv: kv[1])[0]


def _infer_content_type(topic: str) -> str:
    haystack = (topic or "").lower()
    for type_name, keywords in _CONTENT_TYPE_RULES:
        if any(kw in haystack for kw in keywords):
            return type_name
    return "other"


def _format_outlines(outlines: list[list[str]]) -> str:
    if not outlines:
        return "（代表例なし）"
    lines: list[str] = []
    for i, h2s in enumerate(outlines, 1):
        lines.append(f"例 {i}:")
        for h2 in h2s:
            lines.append(f"  - {h2}")
    return "\n".join(lines)


_VERIFICATION_HEADING_RE = re.compile(r"^#{2,3}\s.*確認方法.*$", re.MULTILINE)
_SUMMARY_HEADING_RE = re.compile(r"^##\s.*まとめ.*$", re.MULTILINE)


_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
_NON_PROCEDURE_FENCES = {"text", "txt", "plaintext", "mermaid", "markdown", "md"}


def has_procedure_block(text: str) -> bool:
    """True if the article holds a fenced block that is a command or code, not a diagram (spec-048).

    Fences may be indented (inside list items) and use backticks or tildes; a closing fence must
    repeat the opening character at least as many times. A block whose info string is empty or
    names a language counts, while text-like or diagram fences (text, mermaid, markdown) do not.
    """
    open_fence = ""
    for line in (text or "").splitlines():
        match = _FENCE_RE.match(line)
        if not match:
            continue
        fence, info = match.group(1), match.group(2).strip()
        if open_fence:
            if fence[0] == open_fence[0] and len(fence) >= len(open_fence) and not info:
                open_fence = ""
            continue
        open_fence = fence
        if info.split(" ")[0].lower() not in _NON_PROCEDURE_FENCES:
            return True
    return False


def strip_unverified_notice(text: str) -> str:
    """Remove the unverified notice from an article without a procedure (spec-048).

    The model sometimes copies the spec-044 notice into conceptual articles. The notice only
    applies to procedures, so it is removed here together with a 確認方法 heading that held
    nothing but the notice, or an inline 確認方法： label in front of it.
    """
    if UNVERIFIED_NOTICE not in text:
        return text
    notice = re.escape(UNVERIFIED_NOTICE)
    text = re.sub(rf"^#{{2,3}}[^\n]*確認方法[^\n]*\n\s*{notice}[ \t]*\n?", "", text, flags=re.MULTILINE)
    text = re.sub(rf"\s*確認方法[：:]\s*{notice}", "", text)
    text = re.sub(rf"^[ \t]*{notice}[ \t]*\n?", "", text, flags=re.MULTILINE)
    text = text.replace(UNVERIFIED_NOTICE, "")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def ensure_unverified_notice(text: str) -> str:
    """Guarantee the unverified-verification notice when the author gave no method (spec-044).

    The prompt asks for the notice, but the model does not reliably comply, so the
    guard is enforced here: insert it directly under the first verification heading,
    or add a verification section before the summary (or at the end) when none exists.
    """
    if UNVERIFIED_NOTICE in text:
        return text
    heading = _VERIFICATION_HEADING_RE.search(text)
    if heading:
        return f"{text[:heading.end()]}\n\n{UNVERIFIED_NOTICE}{text[heading.end():]}"
    section = f"## 確認方法\n\n{UNVERIFIED_NOTICE}\n\n"
    summary = _SUMMARY_HEADING_RE.search(text)
    if summary:
        return f"{text[:summary.start()]}{section}{text[summary.start():]}"
    return f"{text.rstrip()}\n\n{section.rstrip()}\n"


def _brief_block(brief: dict | None) -> str:
    if not brief:
        return ""
    labels = {
        "key_message": "一番伝えたいこと",
        "content_type": "記事タイプ",
        "target_readers": "想定読者",
        "purpose": "目的",
        "reader_outcome": "読後にできること",
        "tools_used": "使ったツール",
        "problem": "問題",
        "solution": "解決",
        "code_strategy": "コード方針",
        "visual_plan": "図解方針",
        "prerequisites": "前提知識",
        "environment": "実行環境・バージョン",
        "verification_method": "確認方法",
        "actual_result": "実際の結果",
        "limitations": "適用できない条件",
    }
    lines: list[str] = []
    for key, label in labels.items():
        value = brief.get(key)
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value if str(v).strip())
        if value:
            lines.append(f"- {label}: {value}")
    if not lines:
        return ""
    return "\n\n記事ブリーフ:\n" + "\n".join(lines)


def _source_content_block(source_content: str | None) -> str:
    if not source_content:
        return ""
    trimmed = source_content.strip()
    if len(trimmed) > 12000:
        trimmed = trimmed[:12000] + "\n\n（以降は長いため省略）"
    return "\n\n改善対象の既存本文:\n" + trimmed


def _revision_feedback_block(revision_feedback: str | None) -> str:
    if not revision_feedback:
        return ""
    return "\n\n今回反映するフィードバック:\n" + revision_feedback.strip()
