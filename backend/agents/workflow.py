"""Guided writing workflow helpers for MainAgent."""

import json
import re
from typing import Any, Literal

WorkflowKind = Literal["generate_new", "improve_existing"]

BRIEF_SUGGESTION_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "topics": {"type": "array", "items": {"type": "string"}},
        "purposes": {"type": "array", "items": {"type": "string"}},
        "problems": {"type": "array", "items": {"type": "string"}},
        "solutions": {"type": "array", "items": {"type": "string"}},
        "target_readers": {"type": "array", "items": {"type": "string"}},
        "tools_used": {"type": "array", "items": {"type": "string"}},
        "key_messages": {"type": "array", "items": {"type": "string"}},
        "article_brief": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "topic": {"type": "string"},
                "key_message": {"type": "string"},
                "content_type": {"type": "string"},
                "target_readers": {"type": "string"},
                "purpose": {"type": "string"},
                "reader_outcome": {"type": "string"},
                "tools_used": {"type": "array", "items": {"type": "string"}},
                "problem": {"type": "string"},
                "solution": {"type": "string"},
                "code_strategy": {"type": "string"},
                "visual_plan": {"type": "string"},
            },
            "required": [
                "topic",
                "key_message",
                "content_type",
                "target_readers",
                "purpose",
                "reader_outcome",
                "tools_used",
                "problem",
                "solution",
                "code_strategy",
                "visual_plan",
            ],
        },
    },
    "required": [
        "topics",
        "purposes",
        "problems",
        "solutions",
        "target_readers",
        "tools_used",
        "key_messages",
        "article_brief",
    ],
}

BRIEF_SUGGESTION_SYSTEM = (
    "あなたはAIコーディング / vibe codingの記事ブリーフを作る編集者です。"
    "ユーザーの断片メモや仮アイデアから、記事に使える候補だけを日本語で返してください。"
    "数字による品質評価、いいね予測、係数、p値、R2は絶対に出さないでください。"
)

_FIELD_LABELS = {
    "topic": "トピック",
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
    "outline": "構成案",
    "prerequisites": "前提知識",
    "environment": "実行環境・バージョン",
    "verification_method": "確認方法",
    "actual_result": "実際の結果",
    "limitations": "適用できない条件",
}

PRACTICE_FIELDS = (
    "prerequisites",
    "environment",
    "verification_method",
    "actual_result",
    "limitations",
)


def normalize_brief(
    brief: dict[str, Any] | None,
    message: str,
    topic: str | None,
) -> dict[str, Any]:
    out = dict(brief or {})
    if topic and not out.get("topic"):
        out["topic"] = topic
    if message and not out.get("topic"):
        out["topic"] = _first_line(message)
    tools = out.get("tools_used") or []
    out["tools_used"] = [str(t).strip() for t in tools if str(t).strip()]
    for key in PRACTICE_FIELDS:
        value = out.get(key)
        out[key] = str(value).strip() or None if value is not None else None
    return out


def missing_minimum_fields(
    workflow: WorkflowKind,
    brief: dict[str, Any],
    existing_content: str | None,
) -> list[str]:
    missing: list[str] = []
    if workflow == "generate_new" and not _has_value(brief.get("topic")):
        missing.append("topic")
    if workflow == "improve_existing" and not _has_value(existing_content):
        missing.append("existing_content")
    if not _has_value(brief.get("target_readers")):
        missing.append("target_readers")
    if workflow == "improve_existing" and not _has_value(brief.get("purpose")) and not _has_value(brief.get("reader_outcome")):
        missing.append("purpose")
    return missing


def brief_suggestion_prompt(
    source_text: str,
    input_mode: str | None,
    brief: dict[str, Any],
) -> str:
    mode_label = "明確なアイデア" if input_mode == "idea" else "断片メモ"
    return "\n".join([
        f"入力モード: {mode_label}",
        "",
        "ユーザー入力:",
        source_text.strip()[:5000] or "入力なし",
        "",
        "現在のブリーフ:",
        brief_context(brief) or "未設定",
        "",
        "返す内容:",
        "- topics: 記事タイトルに近い候補を最大3件",
        "- purposes: 記事の目的候補を最大3件",
        "- problems: 記事で扱う問題候補を最大3件",
        "- solutions: 解決アプローチ候補を最大3件",
        "- target_readers: 想定読者候補を最大4件",
        "- tools_used: 入力から読み取れるツール名候補",
        "- key_messages: 読者に一番伝えたいことを一文で表した候補を最大3件（記事全体がこの一文を支える形になるもの）",
        "- article_brief: 最も自然な候補を1つ選んだブリーフ",
        "",
        "空欄が必要な場合は空文字または空配列で返してください。",
    ])


def parse_brief_suggestions(raw: str, current_brief: dict[str, Any], fallback_text: str) -> dict[str, Any]:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return fallback_brief_suggestions(current_brief, fallback_text)
    if not isinstance(data, dict):
        return fallback_brief_suggestions(current_brief, fallback_text)
    suggestions = {
        "topics": _clean_list(data.get("topics")),
        "purposes": _clean_list(data.get("purposes")),
        "problems": _clean_list(data.get("problems")),
        "solutions": _clean_list(data.get("solutions")),
        "target_readers": _clean_list(data.get("target_readers")),
        "tools_used": _clean_list(data.get("tools_used")),
        "key_messages": _clean_list(data.get("key_messages"))[:3],
    }
    article_brief = data.get("article_brief") if isinstance(data.get("article_brief"), dict) else {}
    merged = dict(current_brief)
    for key in (
        "topic",
        "key_message",
        "content_type",
        "target_readers",
        "purpose",
        "reader_outcome",
        "problem",
        "solution",
        "code_strategy",
        "visual_plan",
    ):
        if not _has_value(merged.get(key)) and _has_value(article_brief.get(key)):
            merged[key] = str(article_brief[key]).strip()
    if not _has_value(merged.get("tools_used")):
        merged["tools_used"] = _clean_list(article_brief.get("tools_used")) or suggestions["tools_used"]
    if not _has_value(merged.get("reader_outcome")):
        merged["reader_outcome"] = infer_reader_outcome(merged)
    suggestions["article_brief"] = merged
    return suggestions


def fallback_brief_suggestions(current_brief: dict[str, Any], source_text: str) -> dict[str, Any]:
    topic = _value(current_brief.get("topic"), _first_line(source_text) or "AI コーディングの実践メモ")
    problem = _value(current_brief.get("problem"), "AI コーディング中につまずいた点を整理する")
    solution = _value(current_brief.get("solution"), "試した手順と解決までの流れをまとめる")
    purpose = _value(current_brief.get("purpose"), "同じ状況の読者が再現できる形で共有する")
    readers = _value(current_brief.get("target_readers"), "AI 開発を始めたエンジニア")
    tools = _clean_list(current_brief.get("tools_used")) or _guess_tools(source_text)
    brief = dict(current_brief)
    brief.setdefault("topic", topic)
    brief.setdefault("purpose", purpose)
    brief.setdefault("problem", problem)
    brief.setdefault("solution", solution)
    brief.setdefault("target_readers", readers)
    brief["tools_used"] = _clean_list(brief.get("tools_used")) or tools
    if not _has_value(brief.get("reader_outcome")):
        brief["reader_outcome"] = infer_reader_outcome(brief)
    return {
        "topics": _unique([topic, f"{topic}の実践記録"]),
        "purposes": _unique([purpose]),
        "problems": _unique([problem]),
        "solutions": _unique([solution]),
        "target_readers": _unique([readers, "個人開発者", "フロントエンド開発者"]),
        "tools_used": tools,
        "key_messages": [],
        "article_brief": brief,
    }


def infer_reader_outcome(brief: dict[str, Any]) -> str:
    if _has_value(brief.get("reader_outcome")):
        return str(brief["reader_outcome"]).strip()
    solution = _value(brief.get("solution"), "")
    problem = _value(brief.get("problem"), "")
    if solution:
        return f"{solution}を自分の開発環境で再現できる"
    if problem:
        return f"{problem}への対処方針を理解できる"
    return "AI コーディングの実践手順を自分の作業に応用できる"


def next_question(field: str, workflow: WorkflowKind) -> str:
    questions = {
        "topic": "まずテーマだけ確認させてください。何についての記事にしたいですか？",
        "content_type": "記事タイプだけ確認させてください。チュートリアル、技術ブログ、トラブルシュート、学習メモ、比較記事のどれが近いですか？",
        "target_readers": "想定読者だけ確認させてください。この記事は誰に向けて書きますか？",
        "purpose": "目的だけ確認させてください。この記事で読者に何を伝えたいですか？スキップして標準設定で進めても構いません。",
        "existing_content": "改善したい本文を貼り付けてください。Markdown でも通常の本文でも大丈夫です。",
    }
    base = questions.get(field, "不足している情報を一つだけ確認させてください。")
    if workflow == "improve_existing" and field == "purpose":
        return "改善方針を合わせるため、この記事の目的か、読後に読者ができるようになってほしいことを一つ教えてください。"
    return base


def brief_context(brief: dict[str, Any]) -> str:
    rows: list[str] = []
    for key in (
        "topic",
        "key_message",
        "content_type",
        "target_readers",
        "purpose",
        "reader_outcome",
        "tools_used",
        "problem",
        "solution",
        "code_strategy",
        "visual_plan",
        "outline",
        *PRACTICE_FIELDS,
    ):
        value = brief.get(key)
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value if str(v).strip())
        if _has_value(value):
            rows.append(f"- {_FIELD_LABELS[key]}: {value}")
    return "\n".join(rows)


def outline_from_brief(
    brief: dict[str, Any],
    with_verification: bool = True,
    concise: bool = False,
) -> str:
    topic = _value(brief.get("topic"), "AI コーディングの実践")
    problem = _value(brief.get("problem"), "読者がつまずきやすいポイント")
    solution = _value(brief.get("solution"), "実際に試した解決方法")
    outcome = _value(brief.get("reader_outcome"), infer_reader_outcome(brief))
    if concise:
        sections = [f"# {topic}"]
        key_message = _value(brief.get("key_message"), "")
        if key_message:
            sections.append(f"伝えたいこと: {key_message}")
        sections.extend(["", f"## 問題: {problem}", f"## 解決: {solution}"])
        if _has_value(brief.get("verification_method")):
            sections.append("## 確認方法")
        else:
            sections.append(f"## 読後にできること: {outcome}")
        return "\n".join(sections)
    code = _value(brief.get("code_strategy"), "必要な箇所だけ短いコード例を入れる")
    visual = _value(brief.get("visual_plan"), "必要ならワークフロー図で補う")
    sections = [
        f"# {topic}",
        "",
        "## はじめに",
        "## 背景と読者の前提",
        f"## 問題: {problem}",
        f"## 解決アプローチ: {solution}",
        f"## 実装・手順: {code}",
        f"## 図解・補足: {visual}",
    ]
    if with_verification:
        sections.append("## 確認方法")
    sections.extend([f"## 読後にできること: {outcome}", "## まとめ"])
    return "\n".join(sections)


def analysis_for_existing_content(existing_content: str, brief: dict[str, Any]) -> str:
    has_heading = "##" in existing_content or existing_content.lstrip().startswith("#")
    has_code = "```" in existing_content
    has_link = "http://" in existing_content or "https://" in existing_content
    lines = [
        "貼り付けられた内容を、AI コーディング記事として改善する前提で確認しました。",
        "",
        "改善の方向性:",
    ]
    if has_heading:
        lines.append("- 見出しはあります。読者が流れを追いやすい順序に並べ直す余地があります。")
    else:
        lines.append("- 見出しを整理すると、読者が問題から解決までを追いやすくなります。")
    if has_code:
        lines.append("- コード例は、説明と結びつく箇所に絞って読みやすく整えます。")
    else:
        lines.append("- 必要なら、手順の要点だけ短いコード例を追加します。")
    if has_link:
        lines.append("- リンクは必要な参照だけに絞り、本文の理解を邪魔しない形にします。")
    else:
        lines.append("- 外部リンクを増やすこと自体は目的にせず、必要な参照だけを使います。")
    if brief_context(brief):
        lines.extend(["", "現在のブリーフ:", brief_context(brief)])
    return "\n".join(lines)


def support_suggestions(brief: dict[str, Any]) -> str:
    topic = _value(brief.get("topic"), "このテーマ")
    return "\n".join([
        f"「{topic}」は、この構成で進められます。",
        "",
        "改善ポイント:",
        "- タイトルは、使ったツール名と読者が得られる結果を同時に伝える形にします。",
        "- 導入では、なぜその問題が起きたのかを短く示します。",
        "- 本文は、問題、試したこと、解決、学びの順に並べると追いやすくなります。",
        "- コードは説明と一体で置き、文脈のない長いブロックは避けます。",
        "- 結論では、読者が次に試せる一歩を明確にします。",
    ])


CONTENT_ANALYSIS_SYSTEM = (
    "あなたはAIコーディング / vibe codingの技術記事を、読者が再現・再利用できるかという観点でレビューする編集者です。"
    "貼り付けられた本文を実際に読み、読者が同じ結果を再現するために不足している情報を日本語で具体的に指摘してください。"
    "一般論ではなく、その本文に即した指摘をしてください。"
    "数字による品質評価、いいね予測、係数、p値、R2は絶対に出さないでください。"
)


def content_analysis_prompt(existing_content: str, brief: dict[str, Any]) -> str:
    raw = (existing_content or "").strip()
    if len(raw) > 12000:
        body = raw[:12000] + "\n\n（本文が長いため以降は省略。省略部分について「書かれていない」と断定しないこと）"
    else:
        body = raw
    return "\n".join([
        "次の記事本文を、読者が再現・再利用できるかという観点でレビューしてください。",
        "",
        "現在のブリーフ:",
        brief_context(brief) or "未設定",
        "",
        "記事本文:",
        body or "本文なし",
        "",
        "確認する観点（不足していれば具体的に指摘する）:",
        "- 想定読者と前提知識が明確か",
        "- 実行環境・ツール・モデルのバージョンが必要な箇所で示されているか",
        "- 動作を確認した日付や状況が分かるか",
        "- 期待した結果と実際の結果が区別されているか",
        "- 手順が再現可能な形で並んでいるか",
        "- 適用できない条件や限界が書かれているか",
        "",
        "出力形式:",
        "- はじめに、記事として良い点を1〜2行で述べる。",
        "- そのあと『改善の方向性:』として箇条書きで、上の観点のうち不足しているものを優先的に指摘する。",
        "- スコアや数値評価は出さない。自然な日本語のプレーンテキストで返す。",
    ])


OUTLINE_SUPPORT_SYSTEM = (
    "あなたはAIコーディング / vibe codingの記事構成を設計する編集者です。"
    "ブリーフに基づき、一番伝えたいことを軸に要点を絞った短い記事の構成案と、執筆時の具体的な助言を日本語で作成してください。"
    "数字による品質評価、いいね予測、係数、p値、R2は絶対に出さないでください。"
)

OUTLINE_SUPPORT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "suggestions": {"type": "string"},
        "outline": {"type": "string"},
    },
    "required": ["suggestions", "outline"],
}


def outline_support_prompt(brief: dict[str, Any]) -> str:
    content_type = _value(brief.get("content_type"), "未設定")
    key_message = _value(brief.get("key_message"), "")
    key_line = (
        f"一番伝えたいこと: {key_message}"
        if key_message
        else "一番伝えたいこと: 未設定（ブリーフから、読者に一番伝えたいことを一文で決めてください）"
    )
    return "\n".join([
        "次のブリーフに基づいて、短く焦点の絞れた記事の構成案と執筆の助言を作成してください。",
        "",
        "ブリーフ:",
        brief_context(brief) or "未設定",
        "",
        f"記事タイプ: {content_type}",
        key_line,
        "",
        "構成案（outline）の要件:",
        "- 記事は 700 字程度の短い記事になる。量ではなく、一番伝えたいことを支える要点だけを選ぶ。",
        "- 1 行目は # のタイトル、2 行目は「伝えたいこと: 」に続けて一番伝えたいことを一文で書く。",
        "- 要点は ## の見出しで 3つまで。各見出しの直後に、その節の結論を一文で書く。",
        "- 最後の行に「今回は扱わないこと: 」として、今回あえて書かない内容を短く書く。",
        "- 確認方法の見出しは、ブリーフに確認方法がある場合か、テーマにコマンドやコードの手順が必要な場合だけ入れる。",
        "- 確認方法の見出しを入れる場合は「## 確認方法」とだけ書き、別の言い回しにしない。要点 3 つのうちの最後の 1 つとして数え、ほかの要点は 2 つまでにする。",
        "- ブリーフに無いバージョン、日付、実行結果を見出しや本文の前提として創作しない。",
        "",
        "助言（suggestions）の要件:",
        "- 記事を短く焦点の絞れたものにするための、このブリーフに固有の具体的な助言を 3 行以内で返す。",
        "- 一般論ではなく、上のブリーフの内容に触れて書く。",
        "",
        "outlineはMarkdown文字列、suggestionsはプレーンテキストで返してください。",
    ])


_FORBIDDEN_SCORE_RE = re.compile(
    r"(?:品質|再現性|完成度|クオリティ|評価)\s*(?:スコア|点数|レベル)?\s*[:：]\s*\d"
    r"|\bスコア\s*[:：]?\s*\d"
    r"|\d+\s*/\s*(?:5|10)\b"
    r"|いいね数?\s*[:：約]*\s*\d"
    r"|(?:予測|想定)[^\n]{0,8}いいね"
)


def contains_forbidden_score(text: str) -> bool:
    """True if the text carries a forbidden quality/engagement score pattern.

    Guards the §6 never-invent-numbers red line at the code layer for LLM middle-step
    output. Matches only explicit score/prediction shapes (再現性スコア: 3, 3/5, いいね数 120,
    予測いいね) — never plain version numbers, dates, or counts.
    """
    return bool(_FORBIDDEN_SCORE_RE.search(text or ""))


def _static_outline_support(brief: dict[str, Any]) -> tuple[str, str]:
    return support_suggestions(brief), outline_from_brief(brief, concise=True)


def parse_outline_support(raw: str, brief: dict[str, Any]) -> tuple[str, str]:
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return _static_outline_support(brief)
    if not isinstance(data, dict):
        return _static_outline_support(brief)
    suggestions = data.get("suggestions")
    outline = data.get("outline")
    suggestions_text = str(suggestions).strip() if _has_value(suggestions) else support_suggestions(brief)
    outline_text = str(outline).strip() if _has_value(outline) else ""
    if "#" not in outline_text:
        outline_text = outline_from_brief(brief, concise=True)
    return suggestions_text, outline_text


def proposal_payload(
    workflow: WorkflowKind,
    brief: dict[str, Any],
    outline: str | None = None,
) -> dict[str, Any]:
    next_stage = "rewrite" if workflow == "improve_existing" else "draft"
    full_brief = dict(brief)
    if not _has_value(full_brief.get("reader_outcome")):
        full_brief["reader_outcome"] = infer_reader_outcome(full_brief)
    if outline and not full_brief.get("outline"):
        full_brief["outline"] = outline
    return {
        "topic": _value(full_brief.get("topic"), "AI コーディング記事"),
        "outline": full_brief.get("outline") or outline,
        "target_audience": full_brief.get("target_readers"),
        "angle": full_brief.get("purpose") or full_brief.get("reader_outcome"),
        "workflow": workflow,
        "stage": next_stage,
        "article_brief": full_brief,
    }


def topic_for_generation(brief: dict[str, Any], fallback: str) -> str:
    topic = brief.get("topic")
    if _has_value(topic):
        return str(topic).strip()
    return _first_line(fallback) or "AI コーディング記事"


def _first_line(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip().strip("#").strip()
        if stripped:
            return stripped[:200]
    return ""


def _has_value(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, list):
        return any(str(v).strip() for v in value)
    return bool(str(value).strip())


def _value(value: Any, fallback: str) -> str:
    if isinstance(value, list):
        joined = ", ".join(str(v).strip() for v in value if str(v).strip())
        return joined or fallback
    if _has_value(value):
        return str(value).strip()
    return fallback


def _clean_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return _unique(str(v).strip() for v in value if str(v).strip())


def _unique(values: Any) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in values:
        value = str(raw).strip()
        if not value or value in seen:
            continue
        seen.add(value)
        out.append(value[:200])
    return out


def _guess_tools(text: str) -> list[str]:
    known = [
        "Claude Code",
        "Cursor",
        "GitHub Copilot",
        "Codex",
        "ChatGPT",
        "Gemini CLI",
        "Cline",
        "Windsurf",
        "Devin",
    ]
    lowered = text.lower()
    return [tool for tool in known if tool.lower() in lowered]
