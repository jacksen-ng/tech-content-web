"""Focused checks for concise, key-message-first articles (spec-048).

Dependency-free like tests.test_practice_info. Run with
`docker compose run --rm -T backend python -m tests.test_concise_articles`. Each check is a
plain assert; the runner prints one PASS line per check and raises on the first failure.

Covers testing.md T1-T7: the key message survives the request schema and reaches both prompt
renderers, brief suggestions return key-message candidates but never an outline, the outline
prompt and static fallback follow the short shape, the concise rules reach only generate_new
generations, and the unverified notice is forced only into articles that contain a procedure.
"""

import json

from agents.content_agent import ContentAgent, _brief_block
from agents.main_agent import MainAgent
from agents.prompts import CONCISE_ARTICLE_RULES, UNVERIFIED_NOTICE
from agents.workflow import (
    BRIEF_SUGGESTION_SCHEMA,
    brief_context,
    outline_from_brief,
    outline_support_prompt,
    parse_brief_suggestions,
    proposal_payload,
)
from api.schemas.chat import ArticleBrief

_KEY = "AI に頼む前に、誰のどんな困りごとを解決するかを一文で決める"


class _FakeStep:
    def __init__(self, text: str) -> None:
        self.text = text


class _CapturingProvider:
    name = "fake"

    def __init__(self, reply: str = "# 記事\n## 要点\n本文\n## まとめ") -> None:
        self.reply = reply
        self.user_prompts: list[str] = []
        self.system_prompts: list[str] = []

    def generate(self, messages, system, tools, temperature):
        self.user_prompts.append(messages[0].parts[0].text)
        self.system_prompts.append(system)
        return _FakeStep(self.reply)


class _NoStatsAnalysis:
    def get_publisher_stats(self, publisher):
        return None


class _RecordingContent:
    def __init__(self) -> None:
        self.kwargs: dict = {}

    def generate_article(self, **kwargs):
        self.kwargs = kwargs
        return "# 記事"


def check_schema_round_trip() -> None:
    dumped = ArticleBrief.model_validate({"topic": "X", "key_message": _KEY}).model_dump()
    assert dumped["key_message"] == _KEY, "key_message must survive the schema"
    assert ArticleBrief.model_validate({"topic": "X"}).model_dump()["key_message"] is None


def check_renderers_include_key_message() -> None:
    brief = {"topic": "X", "key_message": _KEY}
    for rendered in (brief_context(brief), _brief_block(brief)):
        assert f"一番伝えたいこと: {_KEY}" in rendered, "key message must render"
    for rendered in (brief_context({"topic": "X"}), _brief_block({"topic": "X"})):
        assert "一番伝えたいこと" not in rendered, "empty key message must not render"


def check_suggestions_key_messages_no_outline() -> None:
    article_brief = BRIEF_SUGGESTION_SCHEMA["properties"]["article_brief"]
    assert "outline" not in article_brief["properties"], "suggestion schema must not ask for an outline"
    assert "outline" not in article_brief["required"]
    assert "key_messages" in BRIEF_SUGGESTION_SCHEMA["required"]
    raw = json.dumps({
        "topics": ["T"],
        "key_messages": ["一", "二", "三", "四"],
        "article_brief": {"topic": "T", "key_message": "一", "outline": "# 古い構成案\n## A"},
    })
    result = parse_brief_suggestions(raw, {}, "notes")
    assert result["key_messages"] == ["一", "二", "三"], "at most three key-message candidates"
    assert result["article_brief"]["key_message"] == "一", "suggested key message fills an empty field"
    assert not result["article_brief"].get("outline"), "suggestions must never carry an outline"
    kept = parse_brief_suggestions(raw, {"key_message": "著者の一文"}, "notes")["article_brief"]
    assert kept["key_message"] == "著者の一文", "author key message wins over the suggestion"


def check_outline_prompt_shape() -> None:
    prompt = outline_support_prompt({"topic": "X", "key_message": _KEY})
    assert _KEY in prompt, "outline prompt must carry the key message"
    assert "3つまで" in prompt, "outline must cap the points at three"
    assert "今回は扱わないこと" in prompt, "outline must state what is left out"
    assert "チュートリアルなら" not in prompt, "old long section template must be gone"
    assert "必ず「確認方法」の見出しを入れる" not in prompt, "verification heading must not be unconditional"
    empty = outline_support_prompt({"topic": "X"})
    assert "一文で決めてください" in empty, "an empty key message asks the model to choose one"


def check_static_outline() -> None:
    brief = {"topic": "X", "key_message": _KEY, "problem": "P", "solution": "S"}
    concise = outline_from_brief(brief, concise=True)
    assert concise.count("\n## ") <= 3, "concise static outline has at most three points"
    assert "## 確認方法" not in concise, "no verification heading without a method"
    assert f"伝えたいこと: {_KEY}" in concise
    with_method = outline_from_brief({**brief, "verification_method": "npm test"}, concise=True)
    assert "## 確認方法" in with_method, "a method keeps the verification heading"
    legacy = outline_from_brief(brief, with_verification=False)
    assert "## 背景と読者の前提" in legacy and "## まとめ" in legacy, "non-concise output unchanged"
    payload = proposal_payload("generate_new", brief, outline=concise)
    assert payload["article_brief"]["key_message"] == _KEY, "the card payload carries the key message"


def check_concise_rules_only_for_generate_new() -> None:
    provider = _CapturingProvider()
    content = ContentAgent(analysis=_NoStatsAnalysis(), library_index=None)
    content.generate_article(provider=provider, topic="X", publisher=None, practice_guard=True, concise=True)
    content.generate_article(provider=provider, topic="X", publisher=None)
    assert CONCISE_ARTICLE_RULES in provider.system_prompts[0], "concise system prompt carries the rules"
    assert CONCISE_ARTICLE_RULES in provider.user_prompts[0], "concise user prompt carries the rules"
    assert "記事が長いほど" not in provider.system_prompts[0], "length-pushing clause must be dropped"
    assert "十分な深さ" not in provider.system_prompts[0], "depth-pushing bullet must be dropped"
    assert "適切なコード例" not in provider.user_prompts[0], "concise template must not ask for code"
    assert CONCISE_ARTICLE_RULES not in provider.system_prompts[1], "default prompt must not carry the rules"
    assert "記事が長いほど" in provider.system_prompts[1], "default engagement block unchanged"

    agent = MainAgent.__new__(MainAgent)
    recorder = _RecordingContent()
    agent._content = recorder
    common = dict(
        provider=provider,
        publisher=None,
        brief={"topic": "X"},
        message="m",
        existing_content="本文",
        revision_feedback=None,
        evidence=None,
        style=None,
        user_profile=None,
    )
    agent._generate_workflow_article(workflow="generate_new", **common)
    assert recorder.kwargs["concise"] is True
    agent._generate_workflow_article(workflow="generate_new", **{**common, "revision_feedback": "短く"})
    assert recorder.kwargs["concise"] is True, "regeneration keeps concise mode"
    agent._generate_workflow_article(workflow="improve_existing", **common)
    assert recorder.kwargs["concise"] is False, "improve_existing stays non-concise"


def check_notice_only_for_procedures() -> None:
    content = ContentAgent(analysis=_NoStatsAnalysis(), library_index=None)
    prose = "# 記事\n導入\n## 要点\n本文\n## まとめ\n終"
    out = content.generate_article(
        provider=_CapturingProvider(prose), topic="X", publisher=None, practice_guard=True, concise=True,
    )
    assert out == prose, "a conceptual article must be returned unchanged"
    diagram = "# 記事\n## 流れ\n```text\n依頼 → 確認\n```\n## まとめ\n終"
    out = content.generate_article(
        provider=_CapturingProvider(diagram), topic="X", publisher=None, practice_guard=True, concise=True,
    )
    assert out == diagram, "a text/diagram fence is not a procedure"
    copied = f"# 記事\n## 要点\n本文\n### 確認方法\n\n{UNVERIFIED_NOTICE}\n\n結びの文。"
    out = content.generate_article(
        provider=_CapturingProvider(copied), topic="X", publisher=None, practice_guard=True, concise=True,
    )
    assert UNVERIFIED_NOTICE not in out and "確認方法" not in out, "a copied notice and its heading are removed"
    assert "結びの文。" in out and "本文" in out, "surrounding prose survives"
    inline = f"# 記事\n## 要点\n本文です。確認方法：{UNVERIFIED_NOTICE}\n\n終"
    out = content.generate_article(
        provider=_CapturingProvider(inline), topic="X", publisher=None, practice_guard=True, concise=True,
    )
    assert out == "# 記事\n## 要点\n本文です。\n\n終", "an inline notice and its label are removed"
    procedural = "# 記事\n## 手順\n```bash\nnpm test\n```\n## まとめ\n終"
    out = content.generate_article(
        provider=_CapturingProvider(procedural), topic="X", publisher=None, practice_guard=True, concise=True,
    )
    assert UNVERIFIED_NOTICE in out, "a procedural article without a method gets the notice"
    for fenced in (
        "# 記事\n## 手順\n1. 実行する\n   ```bash\n   npm test\n   ```\n## まとめ\n終",
        "# 記事\n## 手順\n~~~\nnpm test\n~~~\n## まとめ\n終",
        f"# 記事\n## 手順\n   ```bash\n   npm test\n   ```\n## 確認方法\n{UNVERIFIED_NOTICE}\n## まとめ",
    ):
        out = content.generate_article(
            provider=_CapturingProvider(fenced), topic="X", publisher=None, practice_guard=True, concise=True,
        )
        assert UNVERIFIED_NOTICE in out, "indented and tilde fences count as procedures"
    out = content.generate_article(
        provider=_CapturingProvider(procedural), topic="X", publisher=None, practice_guard=True, concise=True,
        article_brief={"verification_method": "npm test"},
    )
    assert UNVERIFIED_NOTICE not in out, "an author method suppresses the notice"


_CHECKS = [
    check_schema_round_trip,
    check_renderers_include_key_message,
    check_suggestions_key_messages_no_outline,
    check_outline_prompt_shape,
    check_static_outline,
    check_concise_rules_only_for_generate_new,
    check_notice_only_for_procedures,
]


def main() -> None:
    for check in _CHECKS:
        check()
        print(f"PASS: {check.__name__}")
    print(f"ALL {len(_CHECKS)} CONCISE-ARTICLE CHECKS PASSED")


if __name__ == "__main__":
    main()
