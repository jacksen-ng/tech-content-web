"""Helpers translating a UserProfile dict into prompt fragments.

Single source of truth so MainAgent and ContentAgent share the same
level definitions and tone presets. Adapted from the sibling repo's
`service/agent/profile_prompt.py` but narrowed to four fields and
rewritten to target our AI-coding niche (Claude Code / vibe coding /
harness engineering writers) instead of the sibling's general
Zenn/Qiita audience.

A missing or empty profile returns empty strings, which lets the
upstream prompt templates collapse cleanly to the same shape they
had before the profile feature existed.
"""

from typing import Optional

_LEVEL_LABEL = {
    "beginner": "初級",
    "intermediate": "中級",
    "advanced": "上級",
}

_ROLE_LABEL = {
    "student": "学生・独学中",
    "junior": "ジュニア開発者",
    "mid": "中堅開発者・テックリード",
    "senior": "シニア・アーキテクト・CTO",
    "other": "その他",
}

_AI_CODING_TOOLS_LABEL = {
    "claude-code": "Claude Code",
    "cursor": "Cursor",
    "copilot": "GitHub Copilot",
    "codex": "OpenAI Codex",
    "chatgpt": "ChatGPT",
    "other": "その他",
}

_INTEREST_TOPICS_LABEL = {
    "vibe-coding": "vibe coding（自然言語主導の開発）",
    "harness-engineering": "harness engineering（エージェント基盤）",
    "agent-loops": "エージェントループ設計",
    "mcp": "MCP（Model Context Protocol）",
    "skills": "Skills / プラグイン拡張",
    "evals": "eval / ベンチマーク設計",
    "other": "その他",
}


def effective_level(profile: Optional[dict]) -> str:
    if not profile:
        return "intermediate"
    return profile.get("level") or "intermediate"


def level_label(profile: Optional[dict]) -> str:
    return _LEVEL_LABEL.get(effective_level(profile), "中級")


def build_profile_block(profile: Optional[dict]) -> str:
    if not profile:
        return ""

    level = effective_level(profile)
    lines = ["【ユーザー情報（応答スタイル決定用、本文では言及しない）】"]
    lines.append(f"- 経験レベル: {_LEVEL_LABEL.get(level, '中級')}開発者")

    role = profile.get("role")
    if role:
        lines.append(f"- 役割: {_ROLE_LABEL.get(role, role)}")

    tools = profile.get("ai_coding_tools") or []
    if tools:
        labelled = [_AI_CODING_TOOLS_LABEL.get(t, t) for t in tools[:6]]
        lines.append(f"- 普段使う AI コーディングツール: {', '.join(labelled)}")

    topics = profile.get("interest_topics") or []
    if topics:
        labelled = [_INTEREST_TOPICS_LABEL.get(t, t) for t in topics[:6]]
        lines.append(f"- 関心テーマ: {', '.join(labelled)}")

    return "\n".join(lines) + "\n"


_TONE_BEGINNER = """【応答スタイル — 初級開発者向け】
- 専門用語には 1 行の補足を添える（例: 「ハーネス（エージェントの実行基盤）」）
- 抽象概念は具体例から導入し、いきなり定義から始めない
- コード例は完全に動くものを、依存・実行手順込みで提示する
- 「なぜそうするのか」を必ず説明する
- 1 メッセージで扱う新規概念は 2 つまで
- 励まし、不安を取り除き、次の小さな一歩を提示する
- 記事生成時は、同じく学習中の初学者を読者として書く
"""

_TONE_INTERMEDIATE = """【応答スタイル — 中級開発者向け】
- 一般的な専門用語は前提として使用、新規・最新の概念のみ補足する
- 選択肢を提示しつつ、最終判断はユーザーに委ねる
- ベストプラクティスとアンチパターンを併記し、それぞれの根拠を示す
- コード例は要点のみ、boilerplate は省略
- 業務でこのパターンを使うと…という実務寄りの示唆を含める
- 記事生成時は、同じ中堅レイヤーの読者を想定して書く
"""

_TONE_ADVANCED = """【応答スタイル — 上級開発者向け】
- 同業者として対等に対話、基礎の説明は省略する
- 設計判断・トレードオフ・代替案・既知の落とし穴を中心に議論
- カンファレンス・公式ブログ・OSS の議論を引用してよい
- コードは方針提示中心、実装の細部は読み手に委ねる
- 安易な「これが正解」を避け、複数の妥当な選択肢を比較する
- 記事生成時は、シニアエンジニア・OSS contributor を想定する
"""

_TONE_BY_LEVEL = {
    "beginner": _TONE_BEGINNER,
    "intermediate": _TONE_INTERMEDIATE,
    "advanced": _TONE_ADVANCED,
}


def build_tone_block(profile: Optional[dict]) -> str:
    if not profile:
        return ""
    level = effective_level(profile)
    return _TONE_BY_LEVEL.get(level, _TONE_INTERMEDIATE)
