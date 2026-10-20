"""Focused checks for practice-information fields and the no-fabrication guard (spec-044).

Dependency-free like tests.test_guided_steps. Run with
`docker compose run --rm -T backend python -m tests.test_practice_info`. Each check is a
plain assert; the runner prints one PASS line per check and raises on the first failure.

Covers testing.md T1-T5: the five brief fields survive the request schema and reach both
prompt renderers, brief suggestions can never populate them, the outline prompt no longer
asks the model to fill missing practice information, and the generation rule block reaches
the model only for generate_new workflow generations.
"""

import json

from agents.content_agent import ContentAgent, _brief_block, ensure_unverified_notice
from agents.main_agent import MainAgent
from agents.prompts import PRACTICE_INFO_RULES, UNVERIFIED_NOTICE
from agents.workflow import (
    PRACTICE_FIELDS,
    brief_context,
    outline_from_brief,
    normalize_brief,
    outline_support_prompt,
    parse_brief_suggestions,
)
from api.schemas.chat import ArticleBrief

_PRACTICE_VALUES = {
    "prerequisites": "Git の基本操作ができる",
    "environment": "macOS 15 / Node.js 24",
    "verification_method": "npm test を実行する",
    "actual_result": "全テストが成功した",
    "limitations": "Windows では未検証",
}

_LABELS = ["前提知識", "実行環境・バージョン", "確認方法", "実際の結果", "適用できない条件"]


class _FakeStep:
    def __init__(self, text: str) -> None:
        self.text = text


class _CapturingProvider:
    name = "fake"

    def __init__(self) -> None:
        self.user_prompts: list[str] = []
        self.system_prompts: list[str] = []

    def generate(self, messages, system, tools, temperature):
        self.user_prompts.append(messages[0].parts[0].text)
        self.system_prompts.append(system)
        return _FakeStep("# 記事\n## 確認方法\n手順\n## まとめ")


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
    dumped = ArticleBrief.model_validate({"topic": "X", **_PRACTICE_VALUES}).model_dump()
    for key, value in _PRACTICE_VALUES.items():
        assert dumped[key] == value, f"{key} must survive the schema"
    empty = ArticleBrief.model_validate({"topic": "X"}).model_dump()
    for key in PRACTICE_FIELDS:
        assert empty[key] is None, f"{key} must default to None"


def check_renderers_include_fields() -> None:
    brief = {"topic": "X", **_PRACTICE_VALUES}
    for rendered in (brief_context(brief), _brief_block(brief)):
        for label, value in zip(_LABELS, _PRACTICE_VALUES.values()):
            assert f"{label}: {value}" in rendered, f"missing {label} in rendered brief"
    bare = {"topic": "X"}
    for rendered in (brief_context(bare), _brief_block(bare)):
        for label in _LABELS:
            assert label not in rendered, f"empty {label} must not render"


def check_suggestions_cannot_fill_practice_fields() -> None:
    raw = json.dumps({
        "topics": [],
        "article_brief": {
            "topic": "T",
            "environment": "AI が作ったバージョン 9.9",
            "verification_method": "AI が作った確認方法",
        },
    })
    merged = parse_brief_suggestions(raw, {}, "notes")["article_brief"]
    assert not merged.get("environment"), "model must not populate environment"
    assert not merged.get("verification_method"), "model must not populate verification_method"
    kept = parse_brief_suggestions(raw, dict(_PRACTICE_VALUES), "notes")["article_brief"]
    for key, value in _PRACTICE_VALUES.items():
        assert kept[key] == value, f"author value for {key} must survive suggestions"


def check_outline_prompt_no_fill_instruction() -> None:
    prompt = outline_support_prompt({"topic": "X"})
    assert "ブリーフに無ければ見出しとして補う" not in prompt, "old fill instruction must be gone"
    assert "確認方法の見出しは、ブリーフに確認方法がある場合か" in prompt, (
        "outline must keep a verification heading for procedural briefs (spec-048 made it conditional)"
    )
    assert "創作しない" in prompt, "outline must forbid inventing versions or results"
    assert "## 確認方法" in outline_from_brief({"topic": "X"}), "static outline needs the heading"
    assert "## 確認方法" not in outline_from_brief({"topic": "X"}, with_verification=False), (
        "improve_existing static outline must stay unchanged"
    )


def check_guard_reaches_only_generate_new() -> None:
    provider = _CapturingProvider()
    content = ContentAgent(analysis=_NoStatsAnalysis(), library_index=None)
    guarded = content.generate_article(provider=provider, topic="X", publisher=None, practice_guard=True)
    plain = content.generate_article(provider=provider, topic="X", publisher=None)
    assert PRACTICE_INFO_RULES in provider.user_prompts[0], "guarded prompt must carry the rules"
    assert PRACTICE_INFO_RULES in provider.system_prompts[0], "guarded system prompt must carry the rules"
    assert PRACTICE_INFO_RULES not in provider.user_prompts[1], "default prompt must not"
    assert PRACTICE_INFO_RULES not in provider.system_prompts[1], "default system prompt must not"
    assert UNVERIFIED_NOTICE in guarded, "guarded output without a method must carry the notice"
    assert UNVERIFIED_NOTICE not in plain, "unguarded output must be untouched"
    with_method = content.generate_article(
        provider=provider, topic="X", publisher=None, practice_guard=True,
        article_brief={"verification_method": "npm test"},
    )
    assert UNVERIFIED_NOTICE not in with_method, "an author-supplied method must suppress the notice"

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
    assert recorder.kwargs["practice_guard"] is True, "generate_new must enable the guard"
    assert recorder.kwargs["concise"] is True, "generate_new must enable concise mode (spec-048)"
    assert "## 確認方法" not in recorder.kwargs["outline"], (
        "generate_new concise static outline omits the heading without a method (spec-048)"
    )
    agent._generate_workflow_article(workflow="improve_existing", **common)
    assert recorder.kwargs["practice_guard"] is False, "improve_existing must not enable the guard"
    assert recorder.kwargs["concise"] is False, "improve_existing must not enable concise mode"
    assert "## 確認方法" not in recorder.kwargs["outline"], "improve_existing outline unchanged"


def check_unverified_notice_placement() -> None:
    under = ensure_unverified_notice("# T\n## 確認方法：テスト\n本文\n## まとめ\n終")
    assert under.index(UNVERIFIED_NOTICE) < under.index("本文"), "notice goes under the heading"
    assert under.count(UNVERIFIED_NOTICE) == 1
    added = ensure_unverified_notice("# T\n## 手順\n本文\n## まとめ\n終")
    assert added.index("## 確認方法") < added.index("## まとめ"), "missing section goes before summary"
    tail = ensure_unverified_notice("# T\n本文")
    assert tail.rstrip().endswith(UNVERIFIED_NOTICE), "no summary -> section appended"
    already = f"# T\n## 確認方法\n{UNVERIFIED_NOTICE}"
    assert ensure_unverified_notice(already) == already, "idempotent"


def check_blank_practice_values_count_as_missing() -> None:
    normalized = normalize_brief({"topic": "X", "verification_method": "  \n ", "environment": " Node 24 "}, "", None)
    assert normalized["verification_method"] is None, "whitespace-only method must normalize to None"
    assert normalized["environment"] == "Node 24", "values are stripped, not dropped"
    provider = _CapturingProvider()
    content = ContentAgent(analysis=_NoStatsAnalysis(), library_index=None)
    blank = content.generate_article(
        provider=provider, topic="X", publisher=None, practice_guard=True,
        article_brief={"verification_method": "   "},
    )
    assert UNVERIFIED_NOTICE in blank, "whitespace-only method must still trigger the notice"


_CHECKS = [
    check_schema_round_trip,
    check_renderers_include_fields,
    check_suggestions_cannot_fill_practice_fields,
    check_outline_prompt_no_fill_instruction,
    check_guard_reaches_only_generate_new,
    check_unverified_notice_placement,
    check_blank_practice_values_count_as_missing,
]


def main() -> None:
    for check in _CHECKS:
        check()
        print(f"PASS: {check.__name__}")
    print(f"ALL {len(_CHECKS)} PRACTICE-INFO CHECKS PASSED")


if __name__ == "__main__":
    main()
