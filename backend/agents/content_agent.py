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
        notices: list[str] | None = None,
    ) -> str:
        """Generate a full Markdown article.

        When `notices` is given, user-facing messages from the post-generation check (spec-053)
        are appended to it, so the caller can show them next to the article.
        """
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
        check_notices: list[str] = []
        if concise and practice_guard and has_procedure_block(text):
            text, check_notices = self._enforce_verification_section(
                provider=provider,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                text=text,
                article_brief=article_brief,
            )
        elif concise and not has_procedure_block(text):
            text = strip_unverified_notice(text)
        elif practice_guard and not _brief_value(article_brief, "verification_method"):
            text = ensure_unverified_notice(text)
        if notices is not None:
            notices.extend(check_notices)
        return text

    def _enforce_verification_section(
        self,
        provider: LLMProvider,
        system_prompt: str,
        user_prompt: str,
        text: str,
        article_brief: dict | None,
    ) -> tuple[str, list[str]]:
        """Make a procedural concise article carry an exact `## 確認方法` section (spec-053).

        The check runs after generation. A heading that already names 確認方法 is renamed to the
        exact heading. Any remaining shape problem (no verification section, or more than three
        key points plus the closing) triggers at most MAX_SHAPE_RETRIES corrective regenerations.
        When the section is still missing, it is inserted from the brief only: the author's own
        verification method and actual result verbatim, or the unverified notice when the brief
        has no method. Nothing is ever cut to meet the length target; a notice is returned instead.
        """
        verification = _brief_value(article_brief, "verification_method")
        text = normalize_verification_heading(text)
        issues = article_shape_issues(text)
        attempts = 0
        while issues and attempts < MAX_SHAPE_RETRIES:
            attempts += 1
            log.info(f"content_agent shape retry {attempts}: issues={issues}")
            correction = _shape_correction_block(text, issues, bool(verification))
            retry = provider.generate(
                messages=[Message(role="user", parts=[TextPart(text=user_prompt + correction)])],
                system=system_prompt,
                tools=None,
                temperature=0.4,
            )
            candidate = normalize_verification_heading(retry.text.strip())
            if not candidate or not has_procedure_block(candidate):
                continue
            candidate_issues = article_shape_issues(candidate)
            if len(candidate_issues) <= len(issues):
                text, issues = candidate, candidate_issues

        notices: list[str] = []
        if "missing_verification" in issues:
            text = insert_verification_section(text, article_brief)
            if verification:
                notices.append(VERIFICATION_INSERTED_NOTICE)
            else:
                notices.append(VERIFICATION_UNVERIFIED_INSERTED_NOTICE)
            issues = [i for i in issues if i != "missing_verification"]
        if not verification:
            text = ensure_unverified_notice(text)
        if "too_many_sections" in issues:
            notices.append(TOO_MANY_SECTIONS_NOTICE)
        if visible_body_chars(text) > CONCISE_MAX_CHARS:
            notices.append(OVER_LENGTH_NOTICE)
        return text, notices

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

VERIFICATION_HEADING = "## 確認方法"
MAX_SHAPE_RETRIES = 1
CONCISE_MAX_SECTIONS = 4
CONCISE_MAX_CHARS = 700

VERIFICATION_INSERTED_NOTICE = (
    "生成された記事に「確認方法」の節が無かったため、ブリーフに入力された確認方法をそのまま節として追加しました。内容を確認してください。"
)
VERIFICATION_UNVERIFIED_INSERTED_NOTICE = (
    "生成された記事に「確認方法」の節が無かったため、未確認である旨の節を追加しました。確認方法が分かる場合はブリーフに入力して再生成してください。"
)
TOO_MANY_SECTIONS_NOTICE = (
    "要点の節が「確認方法」を含めて 3 つを超えています。必要に応じて節をまとめてください。"
)
OVER_LENGTH_NOTICE = (
    "確認方法などの必要な情報を残したため、本文が目安の 700 字を超えています。"
)

_HEADING_LINE_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t#]*$")
_CLOSING_HEADING_RE = re.compile(r"(まとめ|おわりに|結び|最後に)")


def _brief_value(brief: dict | None, key: str) -> str:
    value = (brief or {}).get(key)
    if isinstance(value, list):
        value = ", ".join(str(v) for v in value if str(v).strip())
    return str(value or "").strip()


def _lines_outside_fences(text: str) -> list[tuple[int, str]]:
    """Return (line index, line) pairs that are not inside a fenced code block."""
    result: list[tuple[int, str]] = []
    open_fence = ""
    for index, line in enumerate((text or "").split("\n")):
        match = _FENCE_RE.match(line)
        if match:
            fence, info = match.group(1), match.group(2).strip()
            if open_fence:
                if fence[0] == open_fence[0] and len(fence) >= len(open_fence) and not info:
                    open_fence = ""
            else:
                open_fence = fence
            continue
        if not open_fence:
            result.append((index, line))
    return result


def _headings(text: str) -> list[tuple[int, int, str]]:
    """Return (line index, level, title) for every Markdown heading outside code fences."""
    found: list[tuple[int, int, str]] = []
    for index, line in _lines_outside_fences(text):
        match = _HEADING_LINE_RE.match(line)
        if match:
            found.append((index, len(match.group(1)), match.group(2).strip()))
    return found


def has_exact_verification_heading(text: str) -> bool:
    """True if the article has an H2 whose text is exactly 確認方法 (spec-053)."""
    return any(level == 2 and title == "確認方法" for _, level, title in _headings(text))


def normalize_verification_heading(text: str) -> str:
    """Rename the first heading that names 確認方法 to the exact `## 確認方法` (spec-053).

    Only a heading that already contains the word is renamed, so a section with another title
    is never rewritten here; that case is left to the shape check and the corrective retry.
    """
    if has_exact_verification_heading(text):
        return text
    lines = text.split("\n")
    for index, _level, title in _headings(text):
        if "確認方法" in title:
            lines[index] = VERIFICATION_HEADING
            return "\n".join(lines)
    return text


def article_shape_issues(text: str) -> list[str]:
    """List the concise-shape problems of a procedural article (spec-053).

    `missing_verification`: no exact `## 確認方法` heading. `too_many_sections`: more than
    three key points plus the closing, i.e. more than CONCISE_MAX_SECTIONS H2 headings.
    """
    issues: list[str] = []
    if not has_exact_verification_heading(text):
        issues.append("missing_verification")
    h2_count = sum(1 for _, level, _ in _headings(text) if level == 2)
    if h2_count > CONCISE_MAX_SECTIONS:
        issues.append("too_many_sections")
    return issues


def _shape_correction_block(text: str, issues: list[str], has_method: bool) -> str:
    rules: list[str] = []
    if "missing_verification" in issues:
        rules.append(
            "- 「## 確認方法」という見出しの節がありません。見出しは「## 確認方法」の文字列だけにしてください。"
        )
        if has_method:
            rules.append("- 確認方法の節は、記事ブリーフの確認方法に基づいて書いてください。")
        else:
            rules.append(
                "- 記事ブリーフに確認方法が無いため、確認方法の節には「この手順の確認方法は著者が未確認です。」とだけ書いてください。"
            )
    rules.append(
        "- 確認方法を要点 3 つのうちの 1 つとして数え、ほかの要点は 2 つまでにまとめ、確認方法の節を結びの直前に置いてください。"
    )
    if "too_many_sections" in issues:
        rules.append("- ## の見出しは、要点 3 つと結びの合計 4 つまでにしてください。")
    rules.append(
        "- 前回の下書きの内容と事実は保ってください。記事ブリーフと取得済みの根拠に無い実行結果、バージョン、数値を新しく加えないでください。"
    )
    return (
        "\n\n前回の下書き:\n"
        + text
        + "\n\n上の下書きは記事の構成の要件を満たしていません。次の点を直した記事全体を、記事本体のみで出力してください。\n"
        + "\n".join(rules)
    )


def insert_verification_section(text: str, brief: dict | None) -> str:
    """Insert a `## 確認方法` section built only from the brief (spec-053).

    The body is the author's verification method and actual result verbatim; without a method
    it is the unverified notice. The section goes before a closing heading when there is one,
    otherwise at the end. Nothing in the existing article is removed.
    """
    method = _brief_value(brief, "verification_method")
    result = _brief_value(brief, "actual_result")
    if method:
        body = method if not result else f"{method}\n\n実際の結果: {result}"
    else:
        body = UNVERIFIED_NOTICE
    section = f"{VERIFICATION_HEADING}\n\n{body}\n"
    lines = text.rstrip().split("\n")
    closing = [index for index, level, title in _headings(text) if level == 2 and _CLOSING_HEADING_RE.search(title)]
    if closing:
        index = closing[-1]
        before = "\n".join(lines[:index]).rstrip()
        after = "\n".join(lines[index:])
        return f"{before}\n\n{section}\n{after}\n"
    return f"{text.rstrip()}\n\n{section}"


_MARKUP_RE = re.compile(r"[#*_`>|\-\[\]()!:]")


def visible_body_chars(text: str) -> int:
    """Count body characters outside code blocks, excluding the H1 title, whitespace and markup.

    This is the approximate measure behind the 700-character notice; it never changes the text.
    """
    count = 0
    for _, line in _lines_outside_fences(text):
        stripped = line.strip()
        if not stripped or re.match(r"^#[ \t]", stripped) or re.match(r"^\|?[ \t:|-]+\|?$", stripped) and "-" in stripped:
            continue
        count += len(re.sub(r"\s", "", _MARKUP_RE.sub("", re.sub(r"\]\([^)]*\)", "]", stripped))))
    return count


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
