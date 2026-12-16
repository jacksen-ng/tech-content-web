"""Dispatcher agent. Owns the tool loop and streams tokens to the client.

Loop shape (provider-neutral; works for Gemini, OpenAI, and the
auto-fallback wrapper):

1. Build messages from session history + the new user message.
2. Up to MAX_TOOL_ITERATIONS times, call provider.generate(). If the
   StepResult has function_calls, execute each via ToolExecutor, append
   the assistant turn + tool-response turns to messages, loop.
3. Once the model produces a tool-free response (or the iteration cap
   is hit), call provider.stream() and yield each text chunk as a
   `token` event. Sentinel chunks (PROVIDER_SWITCH_PREFIX) are
   intercepted and emitted as `provider_switch` events.
4. Emit propose / source events, then `done`.

Quota handling:
- ProviderSwitch raised by AutoFallbackProvider triggers a
  `provider_switch` SSE event; the same call is retried, which now
  routes to the fallback.
- A quota error from a non-auto provider (or from the fallback when
  even it is exhausted) terminates the turn with QUOTA_MESSAGE_JA.
- Serper rate-limits are absorbed inside ToolExecutor (graceful
  degrade).
"""

import logging
import re
from typing import Iterator

from agents.analysis_agent import AnalysisAgent
from agents.content_agent import ContentAgent
from agents.contracts import EvidencePack, FactItem, StyleProfile
from agents.knowledge_agent import KnowledgeAgent
from agents.profile_prompt import build_profile_block, build_tone_block
from agents.tool_facts import build_tool_facts_block
from agents.providers import (
    FunctionCallPart,
    FunctionResponsePart,
    LLMProvider,
    Message,
    ProviderSwitch,
    TextPart,
    ToolDecl,
    parse_switch_chunk,
)
from agents.style_agent import StyleAgent, get_style_agent
from agents.prompts import (
    CONVERSATION_FLOW_TEMPLATE,
    EVIDENCE_BLOCK_TEMPLATE,
    EVIDENCE_EMPTY_FACTS,
    EVIDENCE_RECENCY_FRESH,
    EVIDENCE_RECENCY_HEDGE,
    MAIN_SYSTEM_PROMPT,
    PUBLISHER_BLOCK_TEMPLATE,
)
from agents.tools import ToolExecutor, declarations
from agents.workflow import (
    BRIEF_SUGGESTION_SCHEMA,
    BRIEF_SUGGESTION_SYSTEM,
    CONTENT_ANALYSIS_SYSTEM,
    OUTLINE_SUPPORT_SCHEMA,
    OUTLINE_SUPPORT_SYSTEM,
    analysis_for_existing_content,
    _static_outline_support,
    brief_suggestion_prompt,
    contains_forbidden_score,
    content_analysis_prompt,
    fallback_brief_suggestions,
    infer_reader_outcome,
    missing_minimum_fields,
    next_question,
    normalize_brief,
    outline_from_brief,
    outline_support_prompt,
    parse_brief_suggestions,
    parse_outline_support,
    proposal_payload,
    support_suggestions,
    topic_for_generation,
)
from chat.session_store import Session
from library.index import LibraryIndex
from library.publishers import display_name_for, is_valid_publisher

log = logging.getLogger(__name__)

MAX_TOOL_ITERATIONS = 5
_SERPER_MAX_RESULTS = 5
QUOTA_MESSAGE_JA = "APIキーの利用上限に達しました。日付が変わるまでお待ちください。"

_FACT_TRIGGERS = re.compile(
    r"(latest|newest|recent|release[d]?|version|update|compare|vs\.?|"
    r"最新|最近|リリース|バージョン|アップデート|比較|違い|どっち|どちら)",
    re.IGNORECASE,
)

_OPTIMIZE_KEYWORDS = re.compile(
    r"(改善|添削|レビュー|ドラフト|下書き|修正|書き直|リライト|推敲)",
)

_LONG_MESSAGE_THRESHOLD = 300
_MULTILINE_THRESHOLD = 5


class MainAgent:
    def __init__(
        self,
        library_index: LibraryIndex,
        analysis: AnalysisAgent,
        knowledge: KnowledgeAgent,
        style: StyleAgent | None = None,
    ) -> None:
        self._content = ContentAgent(analysis=analysis, library_index=library_index)
        self._executor = ToolExecutor(
            library_index=library_index,
            analysis=analysis,
            content=self._content,
        )
        self._analysis = analysis
        self._knowledge = knowledge
        self._style = style or get_style_agent()
        self._tool_decls = declarations()

    def stream(
        self,
        session: Session,
        provider: LLMProvider,
        message: str,
        publisher: str | None,
        topic: str | None,
        mode: str,
        web_search: bool,
        user_profile: dict | None = None,
        workflow: str | None = None,
        stage: str | None = None,
        existing_content: str | None = None,
        article_brief: dict | None = None,
        revision_feedback: str | None = None,
    ) -> Iterator[tuple[str, object]]:
        yield ("session", session.session_id)

        if publisher and not is_valid_publisher(publisher):
            publisher = None

        if workflow in {"generate_new", "improve_existing"}:
            yield from self._stream_workflow(
                session=session,
                provider=provider,
                message=message,
                publisher=publisher,
                topic=topic,
                mode=mode,
                web_search=web_search,
                user_profile=user_profile,
                workflow=workflow,
                stage=stage,
                existing_content=existing_content,
                article_brief=article_brief,
                revision_feedback=revision_feedback,
            )
            return

        effective_mode = _detect_conversation_mode(
            message=message,
            requested_mode=mode,
            stored_mode=session.conversation_mode,
            turn_count=session.turn_count,
        )
        session.conversation_mode = effective_mode
        log.info(
            f"mode resolved: provider={provider.name} requested={mode} "
            f"stored={session.conversation_mode} effective={effective_mode} "
            f"turn={session.turn_count}"
        )

        system_prompt = _build_system_prompt(
            publisher=publisher,
            analysis=self._analysis,
            user_profile=user_profile,
            effective_mode=effective_mode,
            turn_count=session.turn_count,
            topic=topic,
        )
        messages = _build_messages(session, message)

        sources: list[dict] = []
        proposes: list[dict] = []
        evidence: EvidencePack | None = None
        style_profile: StyleProfile | None = (
            self._style.load(publisher) if publisher else None
        )
        if _should_ground(message, effective_mode, web_search):
            try:
                evidence = self._knowledge.gather(
                    query=message,
                    publisher_hint=publisher,
                    max_serper=_SERPER_MAX_RESULTS if web_search else 0,
                )
                log.info(
                    f"grounding gate fired: facts={len(evidence.facts)} "
                    f"recent={evidence.has_recent_evidence} notes='{evidence.notes}'"
                )
                for fact in evidence.facts:
                    sources.append({
                        "title": fact.source_title,
                        "url": fact.source_url,
                        "publisher": fact.publisher,
                        "availability": fact.availability,
                        "published_at": fact.published_at,
                    })
                system_prompt = system_prompt + _build_evidence_block(evidence)
            except Exception as exc:
                log.warning(f"grounding gate failed; continuing without evidence: {exc}")

        active_tools = _filter_tools(self._tool_decls, web_search, effective_mode)

        final_text = ""
        used_tools = False
        article_emitted = False

        try:
            for i in range(MAX_TOOL_ITERATIONS):
                if article_emitted:
                    break
                log.info(f"main_agent iter {i + 1}")
                try:
                    step = provider.generate(
                        messages=messages,
                        system=system_prompt,
                        tools=active_tools,
                        temperature=0.7,
                    )
                except ProviderSwitch as sw:
                    yield ("provider_switch", sw.target_name)
                    step = provider.generate(
                        messages=messages,
                        system=system_prompt,
                        tools=active_tools,
                        temperature=0.7,
                    )

                if not step.function_calls:
                    if used_tools:
                        for chunk in provider.stream(
                            messages=messages,
                            system=system_prompt,
                            tools=None,
                            temperature=0.7,
                        ):
                            target = parse_switch_chunk(chunk)
                            if target is not None:
                                yield ("provider_switch", target)
                                continue
                            if chunk:
                                final_text += chunk
                                yield ("token", chunk)
                    else:
                        if step.text:
                            final_text = step.text
                            yield ("token", step.text)
                    break

                used_tools = True
                model_parts: list = [
                    FunctionCallPart(name=fc.name, args=fc.args, id=fc.id)
                    for fc in step.function_calls
                ]
                messages.append(Message(role="assistant", parts=model_parts))

                for fc in step.function_calls:
                    yield ("tool_call", {"name": fc.name, "args": fc.args})
                    result = self._executor.execute(
                        fc.name,
                        fc.args,
                        sources,
                        provider=provider,
                        evidence=evidence,
                        style=style_profile,
                        user_profile=user_profile,
                        proposes=proposes,
                    )
                    if fc.name == "generate_article" and result:
                        log.info("streaming generate_article result directly; skipping LLM follow-up")
                        final_text = result
                        article_emitted = True
                        for piece in _chunk_for_stream(result):
                            yield ("token", piece)
                    messages.append(
                        Message(
                            role="tool",
                            parts=[
                                FunctionResponsePart(
                                    name=fc.name,
                                    response={"result": result},
                                    id=fc.id,
                                )
                            ],
                        )
                    )
            else:
                log.warning("main_agent hit max iterations; final stream without tools")
                for chunk in provider.stream(
                    messages=messages,
                    system=system_prompt,
                    tools=None,
                    temperature=0.7,
                ):
                    target = parse_switch_chunk(chunk)
                    if target is not None:
                        yield ("provider_switch", target)
                        continue
                    if chunk:
                        final_text += chunk
                        yield ("token", chunk)
        except Exception as exc:
            if provider.is_quota_error(exc):
                log.error(f"provider={provider.name} quota: {exc}")
                yield ("error", QUOTA_MESSAGE_JA)
                yield ("done", None)
                return
            log.exception(f"main_agent error: {exc}")
            yield ("error", "内部エラーが発生しました。しばらくしてからもう一度お試しください。")
            yield ("done", None)
            return

        for p in proposes:
            yield ("propose", p)

        for s in _dedupe_sources(sources):
            yield ("source", s)

        session.append("user", message)
        if final_text:
            session.append("assistant", final_text)

        yield ("done", None)

    def _stream_workflow(
        self,
        session: Session,
        provider: LLMProvider,
        message: str,
        publisher: str | None,
        topic: str | None,
        mode: str,
        web_search: bool,
        user_profile: dict | None,
        workflow: str,
        stage: str | None,
        existing_content: str | None,
        article_brief: dict | None,
        revision_feedback: str | None,
    ) -> Iterator[tuple[str, object]]:
        brief = normalize_brief(
            article_brief,
            message="" if stage == "brief_suggest" else message,
            topic=topic,
        )
        missing = missing_minimum_fields(workflow, brief, existing_content)
        sources: list[dict] = []
        deduped_sources: list[dict] = []
        proposes: list[dict] = []
        evidence: EvidencePack | None = None
        style_profile: StyleProfile | None = self._style.load(publisher) if publisher else None
        final_text = ""

        if workflow == "generate_new" and stage == "brief_suggest":
            suggestions = self._suggest_workflow_brief(
                provider=provider,
                source_text=message,
                brief=brief,
            )
            final_text = "ブリーフ候補を作成しました。使いたい候補を選ぶか、自分で編集してください。"
            yield ("brief_suggestions", suggestions)
        elif missing and stage not in {"draft", "rewrite"}:
            final_text = next_question(missing[0], workflow)
        elif workflow == "improve_existing" and stage in {None, "ingest", "analyze", "brief", "advice"}:
            try:
                final_text = self._suggest_content_analysis(
                    provider=provider,
                    existing_content=existing_content or message,
                    brief=brief,
                )
            except ProviderSwitch as sw:
                yield ("provider_switch", sw.target_name)
                final_text = self._suggest_content_analysis(
                    provider=provider,
                    existing_content=existing_content or message,
                    brief=brief,
                )
            final_text += "\n\nこの方針で改善版を生成できます。必要なら、想定読者・目的・読後にできることを調整してください。"
            proposes.append(proposal_payload("improve_existing", brief))
        elif workflow == "generate_new" and stage in {None, "intake", "brief", "outline", "support", "propose_draft"}:
            if not brief.get("reader_outcome"):
                brief["reader_outcome"] = infer_reader_outcome(brief)
            if brief.get("outline"):
                outline = brief["outline"]
                final_text = support_suggestions(brief)
            else:
                try:
                    final_text, outline = self._suggest_outline_and_support(
                        provider=provider,
                        brief=brief,
                    )
                except ProviderSwitch as sw:
                    yield ("provider_switch", sw.target_name)
                    final_text, outline = self._suggest_outline_and_support(
                        provider=provider,
                        brief=brief,
                    )
            brief["outline"] = outline
            final_text += "\n\n構成案:\n" + outline
            final_text += "\n\nこの内容で Markdown 記事を生成できます。"
            proposes.append(proposal_payload("generate_new", brief, outline=outline))
        elif stage in {"draft", "rewrite"} or mode == "draft":
            yield ("phase", {"agent": "main", "state": "active"})
            yield ("phase", {"agent": "main", "state": "done"})
            yield ("phase", {"agent": "knowledge", "state": "active"})
            evidence = self._workflow_evidence(
                message=message,
                brief=brief,
                publisher=publisher,
                workflow=workflow,
                sources=sources,
                web_search=web_search,
            )
            deduped_sources = _dedupe_sources(sources)
            yield (
                "phase",
                {
                    "agent": "knowledge",
                    "state": "done",
                    "meta": {"sources": len(deduped_sources)},
                },
            )
            yield ("phase", {"agent": "content", "state": "active"})
            notices: list[str] = []
            final_text = self._generate_workflow_article(
                provider=provider,
                publisher=publisher,
                workflow=workflow,
                brief=brief,
                message=message,
                existing_content=existing_content,
                revision_feedback=revision_feedback,
                evidence=evidence,
                style=style_profile,
                user_profile=user_profile,
                notices=notices,
            )
            content_meta: dict = {"chars": len(final_text)}
            if notices:
                content_meta["notices"] = notices
            yield (
                "phase",
                {"agent": "content", "state": "done", "meta": content_meta},
            )
        else:
            final_text = "次に進めるため、記事の目的か想定読者を一つだけ教えてください。スキップして標準設定で進めても構いません。"

        for piece in _chunk_for_stream(final_text):
            yield ("token", piece)

        for p in proposes:
            yield ("propose", p)

        for s in deduped_sources:
            yield ("source", s)

        session.conversation_mode = workflow
        session.append("user", message)
        if final_text:
            session.append("assistant", final_text)

        yield ("done", None)

    def _workflow_evidence(
        self,
        message: str,
        brief: dict,
        publisher: str | None,
        workflow: str,
        sources: list[dict],
        web_search: bool,
    ) -> EvidencePack | None:
        query = topic_for_generation(brief, message)
        if workflow == "improve_existing":
            query = f"{query} AI coding article improvement"
        try:
            evidence = self._knowledge.gather(
                query=query,
                publisher_hint=publisher,
                max_serper=_SERPER_MAX_RESULTS if web_search else 0,
            )
            for fact in evidence.facts:
                sources.append({
                    "title": fact.source_title,
                    "url": fact.source_url,
                    "publisher": fact.publisher,
                    "availability": fact.availability,
                    "published_at": fact.published_at,
                })
            return evidence
        except Exception as exc:
            log.warning(f"workflow grounding failed; continuing without evidence: {exc}")
            return None

    def _suggest_workflow_brief(
        self,
        provider: LLMProvider,
        source_text: str,
        brief: dict,
    ) -> dict:
        prompt = brief_suggestion_prompt(
            source_text=source_text,
            input_mode=None,
            brief=brief,
        )
        try:
            raw = provider.generate_json(
                messages=[Message(role="user", parts=[TextPart(text=prompt)])],
                system=BRIEF_SUGGESTION_SYSTEM,
                schema=BRIEF_SUGGESTION_SCHEMA,
                temperature=0.2,
            )
            return parse_brief_suggestions(raw, brief, source_text)
        except Exception as exc:
            if provider.is_quota_error(exc):
                raise
            log.warning(f"brief suggestion failed; using fallback: {exc}")
            return fallback_brief_suggestions(brief, source_text)

    def _suggest_content_analysis(
        self,
        provider: LLMProvider,
        existing_content: str,
        brief: dict,
    ) -> str:
        prompt = content_analysis_prompt(existing_content, brief)
        try:
            step = provider.generate(
                messages=[Message(role="user", parts=[TextPart(text=prompt)])],
                system=CONTENT_ANALYSIS_SYSTEM,
                tools=None,
                temperature=0.3,
            )
            text = step.text.strip()
            if text and contains_forbidden_score(text):
                log.warning("content analysis contained a forbidden score pattern; using static fallback")
            elif text:
                return text
            else:
                log.warning("content analysis LLM returned empty text; using static fallback")
        except ProviderSwitch:
            raise
        except Exception as exc:
            log.warning(f"content analysis LLM failed; using static fallback: {exc}")
        return analysis_for_existing_content(existing_content, brief)

    def _suggest_outline_and_support(
        self,
        provider: LLMProvider,
        brief: dict,
    ) -> tuple[str, str]:
        prompt = outline_support_prompt(brief)
        try:
            raw = provider.generate_json(
                messages=[Message(role="user", parts=[TextPart(text=prompt)])],
                system=OUTLINE_SUPPORT_SYSTEM,
                schema=OUTLINE_SUPPORT_SCHEMA,
                temperature=0.4,
            )
            suggestions, outline = parse_outline_support(raw, brief)
            if contains_forbidden_score(suggestions) or contains_forbidden_score(outline):
                log.warning("outline/support contained a forbidden score pattern; using static fallback")
                return _static_outline_support(brief)
            return suggestions, outline
        except ProviderSwitch:
            raise
        except Exception as exc:
            log.warning(f"outline/support LLM failed; using static fallback: {exc}")
            return _static_outline_support(brief)

    def _generate_workflow_article(
        self,
        provider: LLMProvider,
        publisher: str | None,
        workflow: str,
        brief: dict,
        message: str,
        existing_content: str | None,
        revision_feedback: str | None,
        evidence: EvidencePack | None,
        style: StyleProfile | None,
        user_profile: dict | None,
        notices: list[str] | None = None,
    ) -> str:
        outline = brief.get("outline") or outline_from_brief(
            brief,
            with_verification=workflow == "generate_new",
            concise=workflow == "generate_new",
        )
        topic_text = topic_for_generation(brief, message)
        if workflow == "improve_existing" and not brief.get("topic"):
            topic_text = topic_for_generation(brief, existing_content or message)
        source_content = existing_content if workflow == "improve_existing" else None
        return self._content.generate_article(
            provider=provider,
            topic=topic_text,
            publisher=publisher,
            outline=outline,
            target_audience=brief.get("target_readers"),
            angle=brief.get("purpose") or brief.get("reader_outcome"),
            evidence=evidence,
            style=style,
            user_profile=user_profile,
            article_brief=brief,
            source_content=source_content,
            revision_feedback=revision_feedback,
            practice_guard=workflow == "generate_new",
            concise=workflow == "generate_new",
            notices=notices,
        )


def _build_system_prompt(
    publisher: str | None,
    analysis: AnalysisAgent,
    user_profile: dict | None,
    effective_mode: str,
    turn_count: int,
    topic: str | None,
) -> str:
    publisher_block = ""
    if publisher and is_valid_publisher(publisher):
        stats = analysis.get_publisher_stats(publisher)
        if stats and stats.post_count > 0:
            publisher_block = PUBLISHER_BLOCK_TEMPLATE.format(
                publisher_display=display_name_for(publisher),
                avg_title_chars=stats.avg_title_chars,
                avg_h2_count=stats.avg_h2_count,
                avg_code_blocks=stats.avg_code_blocks,
                avg_body_chars=stats.avg_body_chars,
                representative_outlines=_format_outlines(stats.representative_outlines),
            )
    flow_block = _build_flow_block(effective_mode, turn_count, topic)
    return MAIN_SYSTEM_PROMPT.format(
        profile_block=build_profile_block(user_profile),
        tone_block=build_tone_block(user_profile),
        flow_block=flow_block,
        publisher_block=publisher_block,
        tool_facts_block=build_tool_facts_block(),
    )


_DRAFT_FLOW_BLOCK = """
【今回の指示】
ユーザーは「生成」ボタンを押しており、完成記事の出力を期待しています。
方向性のヒアリングや切り口の提案を続けず、直ちに generate_article ツールを呼び出して完成記事を返してください。
情報が不足している場合は、最も妥当なデフォルト（一般的な対象読者・標準的な切り口）で補ってください。
"""


def _build_flow_block(effective_mode: str, turn_count: int, topic: str | None) -> str:
    if effective_mode == "draft":
        return _DRAFT_FLOW_BLOCK
    if effective_mode not in {"explore", "optimize"}:
        return ""
    topic_line = f"\n現在のトピック: {topic}" if topic else ""
    return CONVERSATION_FLOW_TEMPLATE.format(
        mode=effective_mode,
        turn_count=turn_count,
        topic_line=topic_line,
    )


def _detect_conversation_mode(
    message: str,
    requested_mode: str,
    stored_mode: str | None,
    turn_count: int,
) -> str:
    if requested_mode == "draft":
        return "draft"
    if requested_mode in {"explore", "optimize"}:
        return requested_mode
    if stored_mode in {"explore", "optimize", "draft"}:
        return stored_mode
    if turn_count > 1:
        return stored_mode or "chat"
    signals = (
        len(message) > _LONG_MESSAGE_THRESHOLD,
        bool(_OPTIMIZE_KEYWORDS.search(message or "")),
        (message or "").count("\n") > _MULTILINE_THRESHOLD,
    )
    return "optimize" if any(signals) else "explore"


def _format_outlines(outlines: list[list[str]]) -> str:
    if not outlines:
        return "（代表例なし）"
    lines: list[str] = []
    for i, h2s in enumerate(outlines, 1):
        lines.append(f"例 {i}:")
        for h2 in h2s:
            lines.append(f"  - {h2}")
    return "\n".join(lines)


def _should_ground(message: str, mode: str, web_search: bool) -> bool:
    if mode in {"draft", "optimize"}:
        return True
    if not web_search:
        return False
    return bool(_FACT_TRIGGERS.search(message))


def _build_evidence_block(evidence: EvidencePack) -> str:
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


def _build_messages(session: Session, message: str) -> list[Message]:
    out: list[Message] = []
    for msg in session.messages:
        role = "user" if msg.role == "user" else "assistant"
        out.append(Message(role=role, parts=[TextPart(text=msg.content)]))
    out.append(Message(role="user", parts=[TextPart(text=message)]))
    return out


_GEN_TOOLS_BY_MODE: dict[str, set[str]] = {
    "chat": set(),
    "explore": {"generate_content_advice", "propose_article_generation"},
    "optimize": {"generate_content_advice", "propose_article_generation", "generate_article"},
    "draft": {"generate_article"},
}

_GATED_TOOLS = {
    "generate_content_advice",
    "propose_article_generation",
    "generate_article",
}


def _filter_tools(
    tool_decls: list[ToolDecl],
    web_search: bool,
    mode: str,
) -> list[ToolDecl]:
    allowed_gen = _GEN_TOOLS_BY_MODE.get(mode, set())
    out: list[ToolDecl] = []
    for d in tool_decls:
        if d.name in _GATED_TOOLS:
            if d.name in allowed_gen:
                out.append(d)
            continue
        if d.name == "web_search" and not web_search:
            continue
        out.append(d)
    return out


def _chunk_for_stream(text: str, size: int = 80) -> list[str]:
    if not text:
        return []
    return [text[i : i + size] for i in range(0, len(text), size)]


def _dedupe_sources(sources: list[dict]) -> list[dict]:
    seen: set[str] = set()
    out: list[dict] = []
    for s in sources:
        url = (s.get("url") or "").rstrip("/")
        if not url or url in seen:
            continue
        seen.add(url)
        out.append(s)
    return out
