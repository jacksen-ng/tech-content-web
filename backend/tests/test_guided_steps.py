"""Focused checks for the real guided-writing middle steps (spec-034).

Dependency-free by design: no pytest is installed in this image. Run with
`docker compose run --rm -T backend python -m tests.test_guided_steps`. Each check
is a plain assert; the __main__ runner prints one PASS line per check and raises
on the first failure so the container exits non-zero.

Scope: the two new MainAgent middle-step methods (`_suggest_content_analysis`,
`_suggest_outline_and_support`) return real LLM output on success, fall back to
their static helpers on ANY provider error including quota (option B, spec-034),
issue exactly one LLM call for the combined outline+support step, and thread the
produced outline through. Also covers `parse_outline_support` degradation on bad
or partial JSON. Methods are exercised via `MainAgent.__new__` because neither
touches instance state — only the injected provider.
"""

import json

from agents.main_agent import MainAgent
from agents.providers import ProviderSwitch
from agents.workflow import (
    analysis_for_existing_content,
    outline_from_brief,
    parse_outline_support,
    support_suggestions,
)


class _FakeStep:
    def __init__(self, text: str) -> None:
        self.text = text


class _OkProvider:
    name = "fake"

    def generate(self, messages, system, tools, temperature):
        return _FakeStep("LLM が生成した分析テキスト")

    def generate_json(self, messages, system, schema, temperature):
        return json.dumps({"suggestions": "LLM の助言", "outline": "# タイトル\n## 症状\n## 解決"})


class _RaisingProvider:
    name = "fake"

    def __init__(self, exc: Exception) -> None:
        self._exc = exc

    def generate(self, messages, system, tools, temperature):
        raise self._exc

    def generate_json(self, messages, system, schema, temperature):
        raise self._exc


class _CountingProvider:
    name = "fake"

    def __init__(self) -> None:
        self.generate_calls = 0
        self.generate_json_calls = 0

    def generate(self, messages, system, tools, temperature):
        self.generate_calls += 1
        return _FakeStep("x")

    def generate_json(self, messages, system, schema, temperature):
        self.generate_json_calls += 1
        return json.dumps({"suggestions": "s", "outline": "# o\n## a"})


class _ScoreProvider:
    name = "fake"

    def generate(self, messages, system, tools, temperature):
        return _FakeStep("良い記事です。ただし再現性スコア: 3/5 という印象です。")

    def generate_json(self, messages, system, schema, temperature):
        return json.dumps({"suggestions": "想定いいね数 120 を狙えます", "outline": "# T\n## A"})


def _agent() -> MainAgent:
    return MainAgent.__new__(MainAgent)


def check_analysis_returns_llm_text() -> None:
    result = _agent()._suggest_content_analysis(
        provider=_OkProvider(),
        existing_content="# 既存記事\n本文です",
        brief={"topic": "X"},
    )
    assert result == "LLM が生成した分析テキスト", "successful LLM call should return its text"


def check_analysis_fallback_on_non_quota_error() -> None:
    brief = {"topic": "X", "target_readers": "初心者"}
    content = "# 既存記事\n本文です"
    result = _agent()._suggest_content_analysis(
        provider=_RaisingProvider(RuntimeError("boom")),
        existing_content=content,
        brief=brief,
    )
    assert result == analysis_for_existing_content(content, brief), (
        "non-quota error should fall back to the static analysis"
    )


def check_analysis_fallback_on_quota_error() -> None:
    brief = {"topic": "X", "target_readers": "初心者"}
    content = "# 既存記事\n本文です"
    result = _agent()._suggest_content_analysis(
        provider=_RaisingProvider(RuntimeError("429 quota exceeded high demand")),
        existing_content=content,
        brief=brief,
    )
    assert result == analysis_for_existing_content(content, brief), (
        "quota error must ALSO fall back (option B), never raise from a middle step"
    )


def check_outline_support_single_call() -> None:
    provider = _CountingProvider()
    suggestions, outline = _agent()._suggest_outline_and_support(
        provider=provider,
        brief={"topic": "X", "content_type": "tutorial"},
    )
    assert provider.generate_json_calls == 1, "should issue exactly one generate_json call"
    assert provider.generate_calls == 0, "should not call generate() for the combined step"
    assert suggestions and outline, "both suggestions and outline must be non-empty"


def check_outline_support_fallback_on_quota_error() -> None:
    brief = {"topic": "X", "content_type": "troubleshooting"}
    suggestions, outline = _agent()._suggest_outline_and_support(
        provider=_RaisingProvider(RuntimeError("429 quota exceeded")),
        brief=brief,
    )
    assert suggestions == support_suggestions(brief), "suggestions should fall back to static"
    assert outline == outline_from_brief(brief, concise=True), "outline should fall back to static"


def check_parse_outline_support_bad_json() -> None:
    brief = {"topic": "X"}
    suggestions, outline = parse_outline_support("not valid json", brief)
    assert suggestions == support_suggestions(brief), "bad JSON -> static suggestions"
    assert outline == outline_from_brief(brief, concise=True), "bad JSON -> static outline"


def check_parse_outline_support_missing_keys() -> None:
    brief = {"topic": "X"}
    suggestions, outline = parse_outline_support(json.dumps({"suggestions": ""}), brief)
    assert suggestions == support_suggestions(brief), "empty suggestions -> static"
    assert outline == outline_from_brief(brief, concise=True), "missing outline -> static"


def check_analysis_reraises_provider_switch() -> None:
    try:
        _agent()._suggest_content_analysis(
            provider=_RaisingProvider(ProviderSwitch("openai")),
            existing_content="# a\nb",
            brief={"topic": "X"},
        )
    except ProviderSwitch:
        return
    raise AssertionError("ProviderSwitch must propagate, not degrade to static (finding [2])")


def check_outline_support_reraises_provider_switch() -> None:
    try:
        _agent()._suggest_outline_and_support(
            provider=_RaisingProvider(ProviderSwitch("openai")),
            brief={"topic": "X"},
        )
    except ProviderSwitch:
        return
    raise AssertionError("ProviderSwitch must propagate from outline/support too (finding [2])")


def check_analysis_drops_forbidden_score() -> None:
    brief = {"topic": "X", "target_readers": "初心者"}
    content = "# a\nb"
    result = _agent()._suggest_content_analysis(
        provider=_ScoreProvider(), existing_content=content, brief=brief
    )
    assert result == analysis_for_existing_content(content, brief), (
        "LLM output with a forbidden score must fall back to number-free static (red-line guard, finding [3])"
    )


def check_outline_support_drops_forbidden_score() -> None:
    brief = {"topic": "X"}
    suggestions, outline = _agent()._suggest_outline_and_support(provider=_ScoreProvider(), brief=brief)
    assert suggestions == support_suggestions(brief), "forbidden score in suggestions -> static"
    assert outline == outline_from_brief(brief, concise=True), "forbidden score -> static outline"


def check_parse_outline_support_non_heading_falls_back() -> None:
    brief = {"topic": "X"}
    suggestions, outline = parse_outline_support(
        json.dumps({"suggestions": "良い助言", "outline": "見出しの無い散文です"}), brief
    )
    assert suggestions == "良い助言", "valid suggestions preserved"
    assert outline == outline_from_brief(brief, concise=True), "outline without '#' must fall back to static structure (finding [4])"


_CHECKS = [
    check_analysis_returns_llm_text,
    check_analysis_fallback_on_non_quota_error,
    check_analysis_fallback_on_quota_error,
    check_outline_support_single_call,
    check_outline_support_fallback_on_quota_error,
    check_parse_outline_support_bad_json,
    check_parse_outline_support_missing_keys,
    check_analysis_reraises_provider_switch,
    check_outline_support_reraises_provider_switch,
    check_analysis_drops_forbidden_score,
    check_outline_support_drops_forbidden_score,
    check_parse_outline_support_non_heading_falls_back,
]


def main() -> None:
    for check in _CHECKS:
        check()
        print(f"PASS: {check.__name__}")
    print(f"ALL {len(_CHECKS)} GUIDED-STEP CHECKS PASSED")


if __name__ == "__main__":
    main()
