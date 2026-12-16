"""Focused checks for the exact 確認方法 section in concise articles (spec-053).

Dependency-free like tests.test_concise_articles. Run with
`docker compose run --rm -T backend python -m tests.test_verification_section`. Each check is a
plain assert; the runner prints one PASS line per check and raises on the first failure.

Covers testing.md T1-T9: the prompt rules name the exact heading and count it inside the three
key points, the post-generation check renames only headings that already say 確認方法, a missing
section triggers at most one corrective regeneration, the fallback section is built from the
brief only, conceptual articles are left alone, tables and code survive untouched, and notices
reach the content phase.
"""

import inspect

from agents import content_agent as content_module
from agents.content_agent import (
    MAX_SHAPE_RETRIES,
    OVER_LENGTH_NOTICE,
    TOO_MANY_SECTIONS_NOTICE,
    VERIFICATION_INSERTED_NOTICE,
    VERIFICATION_UNVERIFIED_INSERTED_NOTICE,
    ContentAgent,
    article_shape_issues,
    has_exact_verification_heading,
    normalize_verification_heading,
    visible_body_chars,
)
from agents.main_agent import MainAgent
from agents.prompts import (
    CONCISE_ARTICLE_RULES,
    CONTENT_GENERATION_USER_TEMPLATE_CONCISE,
    PRACTICE_INFO_RULES,
    UNVERIFIED_NOTICE,
)
from agents.workflow import outline_from_brief, outline_support_prompt


class _FakeStep:
    def __init__(self, text: str) -> None:
        self.text = text


class _ScriptedProvider:
    name = "fake"

    def __init__(self, *replies: str) -> None:
        self.replies = list(replies)
        self.user_prompts: list[str] = []

    def generate(self, messages, system, tools, temperature):
        self.user_prompts.append(messages[0].parts[0].text)
        reply = self.replies[min(len(self.user_prompts) - 1, len(self.replies) - 1)]
        return _FakeStep(reply)


class _NoStatsAnalysis:
    def get_publisher_stats(self, publisher):
        return None


class _RecordingContent:
    def __init__(self) -> None:
        self.kwargs: dict = {}

    def generate_article(self, **kwargs):
        self.kwargs = kwargs
        return "# 記事"


_CODE = "```python\nprint(1)\n```"


def _generate(provider, brief=None):
    notices: list[str] = []
    content = ContentAgent(analysis=_NoStatsAnalysis(), library_index=None)
    out = content.generate_article(
        provider=provider,
        topic="X",
        publisher=None,
        practice_guard=True,
        concise=True,
        article_brief=brief,
        notices=notices,
    )
    return out, notices


def check_prompt_rules() -> None:
    assert "分量と構成の指示より優先する" in PRACTICE_INFO_RULES, "practice rules outrank length and shape"
    assert "「## 確認方法」という見出し" in PRACTICE_INFO_RULES, "the exact heading is named"
    assert "入力例で説明を確かめる" in PRACTICE_INFO_RULES, "paraphrased headings are ruled out"
    assert "省かないでください" in PRACTICE_INFO_RULES, "length must not drop verification"
    assert "要点 3 つのうちの 1 つとして数え" in CONCISE_ARTICLE_RULES, "verification counts inside three"
    assert "確認方法は削らず" in CONCISE_ARTICLE_RULES, "the 700-char rule keeps verification"
    assert "### は使わないでください" in CONCISE_ARTICLE_RULES, "no H3 rule kept"
    assert "500〜600 字" in CONCISE_ARTICLE_RULES and "700 字" in CONCISE_ARTICLE_RULES, "length target kept"
    assert "「## 確認方法」にする" in CONTENT_GENERATION_USER_TEMPLATE_CONCISE
    prompt = outline_support_prompt({"topic": "X"})
    assert "「## 確認方法」とだけ書き" in prompt, "outline prompt names the exact heading"
    assert "最後の 1 つとして数え" in prompt, "outline counts verification inside three"


def check_static_outline_counts_verification() -> None:
    brief = {"topic": "X", "problem": "P", "solution": "S", "verification_method": "npm test"}
    outline = outline_from_brief(brief, concise=True)
    headings = [line for line in outline.splitlines() if line.startswith("## ")]
    assert len(headings) == 3, "three points including verification"
    assert headings[-1] == "## 確認方法", "verification is the last point"
    without = outline_from_brief({**brief, "verification_method": ""}, concise=True)
    assert "## 確認方法" not in without and without.count("\n## ") == 3, "no method keeps three points"


def check_normalize_heading() -> None:
    assert normalize_verification_heading("## 確認方法\n本文") == "## 確認方法\n本文"
    renamed = normalize_verification_heading("# T\n### 確認方法：テスト\n本文")
    assert has_exact_verification_heading(renamed), "a heading naming 確認方法 is renamed"
    other = "# T\n## 入力例で説明を確かめる\n本文"
    assert normalize_verification_heading(other) == other, "an unrelated title is never rewritten"
    fenced = "# T\n```bash\n## 確認方法\n```\n本文"
    assert normalize_verification_heading(fenced) == fenced, "a comment inside a code block is ignored"
    assert not has_exact_verification_heading(fenced)


def check_case_a_retry_fixes_heading() -> None:
    first = f"# T\n導入\n## 目的を尋ねる\n{_CODE}\n## 入力例で説明を確かめる\n確かめる\n## まとめ\n終"
    fixed = f"# T\n導入\n## 目的を尋ねる\n{_CODE}\n## 確認方法\npython3 sample.py を実行する\n## まとめ\n終"
    provider = _ScriptedProvider(first, fixed)
    out, notices = _generate(provider, {"verification_method": "python3 sample.py を実行する"})
    assert len(provider.user_prompts) == 2, "one corrective regeneration"
    assert "前回の下書き" in provider.user_prompts[1] and first in provider.user_prompts[1]
    assert out == fixed and notices == [], "the corrected draft is used without a notice"


def check_case_a_fallback_uses_brief_verbatim() -> None:
    draft = f"# T\n導入\n## 手順\n{_CODE}\n## まとめ\n終"
    provider = _ScriptedProvider(draft)
    brief = {"verification_method": "python3 sample.py を実行する"}
    out, notices = _generate(provider, brief)
    assert len(provider.user_prompts) == 1 + MAX_SHAPE_RETRIES, "retries are bounded"
    assert "## 確認方法\n\npython3 sample.py を実行する" in out, "the brief method is inserted verbatim"
    assert out.index("## 確認方法") < out.index("## まとめ"), "inserted before the closing"
    assert "実際の結果" not in out, "no result is invented when the brief has none"
    assert UNVERIFIED_NOTICE not in out
    assert notices == [VERIFICATION_INSERTED_NOTICE]
    with_result = _generate(_ScriptedProvider(draft), {**brief, "actual_result": "300 が出力された"})[0]
    assert "実際の結果: 300 が出力された" in with_result, "the author result is copied, not reworded"


def check_case_b_no_method() -> None:
    draft = f"# T\n導入\n## 手順\n{_CODE}\n## まとめ\n終"
    out, notices = _generate(_ScriptedProvider(draft), None)
    assert f"## 確認方法\n\n{UNVERIFIED_NOTICE}" in out, "the unverified notice section is added"
    assert notices == [VERIFICATION_UNVERIFIED_INSERTED_NOTICE]
    good = f"# T\n導入\n## 手順\n{_CODE}\n## 確認方法\n{UNVERIFIED_NOTICE}\n## まとめ\n終"
    provider = _ScriptedProvider(good)
    out, notices = _generate(provider, None)
    assert len(provider.user_prompts) == 1 and out == good and notices == [], "a compliant draft is kept"


def check_case_c_conceptual() -> None:
    prose = "# T\n導入\n## 考え方\n本文\n## 進め方\n本文\n## まとめ\n終"
    provider = _ScriptedProvider(prose)
    out, notices = _generate(provider, {"verification_method": ""})
    assert len(provider.user_prompts) == 1, "no retry for a conceptual article"
    assert out == prose and notices == [], "no verification section is forced"


def check_case_d_table_untouched() -> None:
    table = "| 処理 | price | total |\n| --- | ---: | ---: |\n| ループ前 | — | 0 |\n| 1回目 | 100 | 100 |\n| 2回目 | 200 | 300 |"
    article = f"# T\n導入\n## 変数を追う\n{table}\n\n{_CODE}\n## 確認方法\n実行する\n## まとめ\n終"
    out, notices = _generate(_ScriptedProvider(article), {"verification_method": "実行する"})
    assert table in out, "the table is passed through unchanged"
    assert notices == []


def check_case_e_too_many_sections() -> None:
    crowded = (
        f"# T\n導入\n## 一\n{_CODE}\n## 二\nb\n## 三\nc\n## 確認方法\n実行する\n## まとめ\n終"
    )
    folded = f"# T\n導入\n## 一\n{_CODE}\n## 二\nb\n## 確認方法\n実行する\n## まとめ\n終"
    assert article_shape_issues(crowded) == ["too_many_sections"]
    provider = _ScriptedProvider(crowded, folded)
    out, notices = _generate(provider, {"verification_method": "実行する"})
    assert len(provider.user_prompts) == 2 and out == folded and notices == []
    stuck = _ScriptedProvider(crowded)
    out, notices = _generate(stuck, {"verification_method": "実行する"})
    assert out == crowded, "nothing is deleted to meet the shape"
    assert notices == [TOO_MANY_SECTIONS_NOTICE]


def check_over_length_notice() -> None:
    long_body = "あ" * 720
    article = f"# T\n{long_body}\n## 手順\n{_CODE}\n## 確認方法\n実行する\n## まとめ\n終"
    assert visible_body_chars(article) > 700
    out, notices = _generate(_ScriptedProvider(article), {"verification_method": "実行する"})
    assert out == article and OVER_LENGTH_NOTICE in notices, "over-length is reported, not cut"
    assert visible_body_chars(f"# Title\n本文です。\n{_CODE}\n| a | b |\n| --- | --- |") == 7


def check_no_topic_hardcoding() -> None:
    source = inspect.getsource(content_module)
    for literal in ("Python", "sample.py", "300", "prices"):
        assert literal not in source, f"post-generation check must not hardcode {literal}"


def check_notices_reach_main_agent() -> None:
    agent = MainAgent.__new__(MainAgent)
    recorder = _RecordingContent()
    agent._content = recorder
    sink: list[str] = []
    agent._generate_workflow_article(
        provider=None,
        publisher=None,
        workflow="generate_new",
        brief={"topic": "X"},
        message="m",
        existing_content=None,
        revision_feedback=None,
        evidence=None,
        style=None,
        user_profile=None,
        notices=sink,
    )
    assert recorder.kwargs["notices"] is sink, "the notice list is passed through"


_CHECKS = [
    check_prompt_rules,
    check_static_outline_counts_verification,
    check_normalize_heading,
    check_case_a_retry_fixes_heading,
    check_case_a_fallback_uses_brief_verbatim,
    check_case_b_no_method,
    check_case_c_conceptual,
    check_case_d_table_untouched,
    check_case_e_too_many_sections,
    check_over_length_notice,
    check_no_topic_hardcoding,
    check_notices_reach_main_agent,
]


def main() -> None:
    for check in _CHECKS:
        check()
        print(f"PASS: {check.__name__}")
    print(f"ALL {len(_CHECKS)} VERIFICATION-SECTION CHECKS PASSED")


if __name__ == "__main__":
    main()
