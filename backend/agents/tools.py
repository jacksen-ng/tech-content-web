"""Provider-neutral tool surface for MainAgent.

Tools are declared as ToolDecl (provider-agnostic). Each handler reads
from LibraryIndex / AnalysisAgent / ContentAgent / Serper, returns a
string (fed back to the LLM as the function response), and may append
entries to a per-turn `sources` accumulator which the route surfaces as
SSE `source` events.

Quota handling:
- A SerperRateLimitError raised by `web_search` is caught here and
  returned to the LLM as a graceful "search unavailable" message — the
  agent continues with local tools. LLM-side quota errors bubble all
  the way up to MainAgent so the route can short-circuit the turn (or
  the auto provider can swap to the fallback).
"""

import logging

from agents.analysis_agent import AnalysisAgent
from agents.content_agent import ContentAgent
from agents.contracts import EvidencePack, StyleProfile
from agents.providers import LLMProvider, ToolDecl, ToolParam
from library.index import LibraryIndex
from library.publishers import all_publishers, display_name_for, is_valid_publisher
from library.search import score_by_title
from search.serper import SerperRateLimitError, search as serper_search

log = logging.getLogger(__name__)

MAX_FIND_RELATED = 5
WEB_SEARCH_NUM = 8


def declarations() -> list[ToolDecl]:
    return [
        ToolDecl(
            name="web_search",
            description=(
                "Web 上の最新情報を検索する。ユーザーの質問が最新の技術動向、"
                "製品バージョン、リリース情報など時間に依存する内容を含む場合に使用する。"
                "ライブラリ（Anthropic / OpenAI / Google の社内コーパス）に該当が無いときの"
                "補助として利用すること。"
            ),
            params=[
                ToolParam(
                    name="query",
                    type="string",
                    description="検索クエリ。具体的かつ短いキーワード列を推奨。",
                ),
            ],
            required=["query"],
        ),
        ToolDecl(
            name="find_related_posts",
            description=(
                "社内ライブラリ（Anthropic / OpenAI / Google のスクレイプ済み記事）"
                "からトピックに関連する記事を検索する。"
                "publisher は 'anthropic' / 'openai' / 'google' のいずれか、または省略可。"
            ),
            params=[
                ToolParam(name="query", type="string", description="関連記事を探すクエリ。"),
                ToolParam(
                    name="publisher",
                    type="string",
                    description="絞り込む出版元 (anthropic / openai / google) — 任意。",
                    nullable=True,
                ),
            ],
            required=["query"],
        ),
        ToolDecl(
            name="get_publisher_stats",
            description=(
                "指定した出版元（anthropic / openai / google）の構造統計を取得する。"
                "平均タイトル文字数、H2 数、コードブロック数、本文長などを返す。"
                "記事の構成・フォーマットを提案する際に使用する。"
            ),
            params=[
                ToolParam(
                    name="publisher",
                    type="string",
                    description="anthropic / openai / google のいずれか。",
                ),
            ],
            required=["publisher"],
        ),
        ToolDecl(
            name="propose_article_generation",
            description=(
                "完成記事を生成する準備が整ったタイミングで、ユーザーに確認チップを表示するための提案を出す。"
                "topic は必須。outline / target_audience / angle は揃っているものだけ含める。"
                "このツールは記事を生成しない。ユーザーの「はい」承認を待つためのチップを表示するだけ。"
                "テーマ・対象読者・切り口の 3 要素が揃った時、または同じ話題で 3 ターン以上応答した時に使う。"
            ),
            params=[
                ToolParam(name="topic", type="string"),
                ToolParam(name="outline", type="string", nullable=True),
                ToolParam(name="target_audience", type="string", nullable=True),
                ToolParam(name="angle", type="string", nullable=True),
            ],
            required=["topic"],
        ),
        ToolDecl(
            name="generate_content_advice",
            description=(
                "特定のトピックに対して、執筆方針の助言だけを返す。"
                "タイトル案 3 つ・推奨構成・読者を引き込むポイント・コード例の提案を返し、"
                "完成記事の本文は出力しない。"
                "ユーザーがまだ書く方向を探っている段階（explore フェーズ）で利用する。"
            ),
            params=[
                ToolParam(name="topic", type="string"),
                ToolParam(
                    name="publisher",
                    type="string",
                    nullable=True,
                    description="anthropic / openai / google のいずれか、または省略可。",
                ),
                ToolParam(name="target_audience", type="string", nullable=True),
            ],
            required=["topic"],
        ),
        ToolDecl(
            name="generate_article",
            description=(
                "ユーザーとの会話で方向性が固まった後、完全な技術記事を Markdown で生成する。"
                "topic は必須。publisher を指定すると、その出版元の文体・構造を踏襲する。"
            ),
            params=[
                ToolParam(name="topic", type="string"),
                ToolParam(
                    name="publisher",
                    type="string",
                    nullable=True,
                    description="anthropic / openai / google のいずれか、または省略可。",
                ),
                ToolParam(name="outline", type="string", nullable=True),
                ToolParam(name="target_audience", type="string", nullable=True),
                ToolParam(name="angle", type="string", nullable=True),
            ],
            required=["topic"],
        ),
    ]


class ToolExecutor:
    def __init__(
        self,
        library_index: LibraryIndex,
        analysis: AnalysisAgent,
        content: ContentAgent,
    ) -> None:
        self._library = library_index
        self._analysis = analysis
        self._content = content

    def execute(
        self,
        name: str,
        args: dict,
        sources: list[dict],
        provider: LLMProvider,
        evidence: EvidencePack | None = None,
        style: StyleProfile | None = None,
        user_profile: dict | None = None,
        proposes: list[dict] | None = None,
    ) -> str:
        try:
            if name == "web_search":
                return self._web_search(args, sources)
            if name == "find_related_posts":
                return self._find_related_posts(args, sources)
            if name == "get_publisher_stats":
                return self._get_publisher_stats(args)
            if name == "propose_article_generation":
                return self._propose_article_generation(args, proposes=proposes)
            if name == "generate_content_advice":
                return self._generate_content_advice(
                    args,
                    provider=provider,
                    evidence=evidence,
                    style=style,
                    user_profile=user_profile,
                )
            if name == "generate_article":
                return self._generate_article(
                    args,
                    provider=provider,
                    evidence=evidence,
                    style=style,
                    user_profile=user_profile,
                )
        except SerperRateLimitError:
            log.warning("serper quota hit; degrading web_search to empty")
            return "（Web 検索の上限に達しました。ライブラリ内の情報のみで回答します。）"
        return f"unknown tool: {name}"

    def _web_search(self, args: dict, sources: list[dict]) -> str:
        query = (args.get("query") or "").strip()
        if not query:
            return "検索クエリが空です。"
        hits = serper_search(query, num_results=WEB_SEARCH_NUM)
        if not hits:
            return "検索結果が見つかりませんでした。"
        lines: list[str] = []
        for i, h in enumerate(hits, 1):
            sources.append({"title": h.title, "url": h.link, "publisher": "web"})
            lines.append(f"{i}. {h.title}\n   {h.snippet}\n   URL: {h.link}")
        return "\n".join(lines)

    def _find_related_posts(self, args: dict, sources: list[dict]) -> str:
        query = (args.get("query") or "").strip()
        publisher = args.get("publisher")
        if publisher and not is_valid_publisher(publisher):
            publisher = None

        self._library.ensure_loaded()
        publishers_to_scan = [publisher] if publisher else list(all_publishers())
        candidates: list[tuple[int, dict]] = []
        for pub in publishers_to_scan:
            posts, _ = self._library.posts_for_publisher(pub, limit=200, offset=0)
            for score, rec in score_by_title(query, posts):
                candidates.append((score, {
                    "title": rec.title,
                    "url": rec.url,
                    "publisher": rec.publisher,
                    "source": rec.source,
                }))

        candidates.sort(key=lambda x: x[0], reverse=True)
        top = [c[1] for c in candidates[:MAX_FIND_RELATED]]
        if not top:
            return "ライブラリ内に関連する記事は見つかりませんでした。"

        lines: list[str] = []
        for i, post in enumerate(top, 1):
            sources.append({
                "title": post["title"],
                "url": post["url"],
                "publisher": post["publisher"],
            })
            lines.append(f"{i}. [{post['publisher']}/{post['source']}] {post['title']}\n   URL: {post['url']}")
        return "\n".join(lines)

    def _get_publisher_stats(self, args: dict) -> str:
        publisher = (args.get("publisher") or "").strip()
        if not is_valid_publisher(publisher):
            return f"未知の出版元: {publisher}"
        stats = self._analysis.get_publisher_stats(publisher)
        if stats is None or stats.post_count == 0:
            return f"{display_name_for(publisher)} の統計データはまだ揃っていません。"
        return (
            f"出版元: {display_name_for(publisher)}（{stats.post_count} 件）\n"
            f"- 平均タイトル文字数: {stats.avg_title_chars} 文字\n"
            f"- 平均章節（H2）数: {stats.avg_h2_count}\n"
            f"- 平均コードブロック数: {stats.avg_code_blocks}\n"
            f"- 平均本文長: {stats.avg_body_chars} 文字"
        )

    def _generate_article(
        self,
        args: dict,
        provider: LLMProvider,
        evidence: EvidencePack | None = None,
        style: StyleProfile | None = None,
        user_profile: dict | None = None,
    ) -> str:
        topic = (args.get("topic") or "").strip()
        if not topic:
            return "トピックが指定されていません。"
        publisher = args.get("publisher")
        if publisher and not is_valid_publisher(publisher):
            publisher = None
        return self._content.generate_article(
            provider=provider,
            topic=topic,
            publisher=publisher,
            outline=args.get("outline"),
            target_audience=args.get("target_audience"),
            angle=args.get("angle"),
            evidence=evidence,
            style=style,
            user_profile=user_profile,
        )

    def _propose_article_generation(
        self,
        args: dict,
        proposes: list[dict] | None,
    ) -> str:
        topic = (args.get("topic") or "").strip()
        if not topic:
            return "トピックが指定されていません。"
        payload = {
            "topic": topic,
            "outline": args.get("outline"),
            "target_audience": args.get("target_audience"),
            "angle": args.get("angle"),
        }
        if proposes is not None:
            proposes.append(payload)
        return "提案を表示しました。ユーザーの承認を待ち、追加の質問は控えてください。"

    def _generate_content_advice(
        self,
        args: dict,
        provider: LLMProvider,
        evidence: EvidencePack | None = None,
        style: StyleProfile | None = None,
        user_profile: dict | None = None,
    ) -> str:
        topic = (args.get("topic") or "").strip()
        if not topic:
            return "トピックが指定されていません。"
        publisher = args.get("publisher")
        if publisher and not is_valid_publisher(publisher):
            publisher = None
        return self._content.process_topic(
            provider=provider,
            topic=topic,
            publisher=publisher,
            target_audience=args.get("target_audience"),
            evidence=evidence,
            style=style,
            user_profile=user_profile,
        )
