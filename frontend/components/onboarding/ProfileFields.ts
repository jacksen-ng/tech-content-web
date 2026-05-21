import type { UserLevel, UserRole } from '@/lib/types'

export const LEVEL_OPTIONS: { value: UserLevel; label: string; description: string }[] = [
  { value: 'beginner', label: '初級', description: '専門用語に補足が欲しい / 完全な実行コードを見たい' },
  { value: 'intermediate', label: '中級', description: '要点だけでよい / 選択肢と根拠を一緒に欲しい' },
  { value: 'advanced', label: '上級', description: '同業者として議論したい / 設計判断とトレードオフを掘り下げたい' },
]

export const ROLE_OPTIONS: { value: UserRole; label: string }[] = [
  { value: 'student', label: '学生・独学中' },
  { value: 'junior', label: 'ジュニア開発者' },
  { value: 'mid', label: '中堅開発者・テックリード' },
  { value: 'senior', label: 'シニア・アーキテクト・CTO' },
  { value: 'other', label: 'その他' },
]

export const AI_CODING_TOOL_OPTIONS: { value: string; label: string }[] = [
  { value: 'claude-code', label: 'Claude Code' },
  { value: 'cursor', label: 'Cursor' },
  { value: 'copilot', label: 'GitHub Copilot' },
  { value: 'codex', label: 'OpenAI Codex' },
  { value: 'chatgpt', label: 'ChatGPT' },
  { value: 'other', label: 'その他' },
]

export const INTEREST_TOPIC_OPTIONS: { value: string; label: string }[] = [
  { value: 'vibe-coding', label: 'vibe coding' },
  { value: 'harness-engineering', label: 'harness engineering' },
  { value: 'agent-loops', label: 'エージェントループ設計' },
  { value: 'mcp', label: 'MCP' },
  { value: 'skills', label: 'Skills / プラグイン拡張' },
  { value: 'evals', label: 'eval / ベンチマーク' },
  { value: 'other', label: 'その他' },
]
