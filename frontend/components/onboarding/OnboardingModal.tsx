'use client'

import { X } from 'lucide-react'
import { useEffect, useState } from 'react'
import type { UserLevel, UserProfile, UserRole } from '@/lib/types'
import {
  AI_CODING_TOOL_OPTIONS,
  INTEREST_TOPIC_OPTIONS,
  LEVEL_OPTIONS,
  ROLE_OPTIONS,
} from './ProfileFields'

interface OnboardingModalProps {
  open: boolean
  initial: UserProfile | null
  onSubmit: (profile: UserProfile) => void
  onDismiss: () => void
}

export function OnboardingModal({ open, initial, onSubmit, onDismiss }: OnboardingModalProps) {
  const [level, setLevel] = useState<UserLevel>(initial?.level ?? 'intermediate')
  const [role, setRole] = useState<UserRole | ''>(initial?.role ?? '')
  const [tools, setTools] = useState<string[]>(initial?.ai_coding_tools ?? [])
  const [topics, setTopics] = useState<string[]>(initial?.interest_topics ?? [])

  useEffect(() => {
    if (!open) return
    setLevel(initial?.level ?? 'intermediate')
    setRole(initial?.role ?? '')
    setTools(initial?.ai_coding_tools ?? [])
    setTopics(initial?.interest_topics ?? [])
  }, [open, initial])

  if (!open) return null

  const submit = () => {
    onSubmit({
      level,
      role: role || null,
      ai_coding_tools: tools,
      interest_topics: topics,
    })
  }

  return (
    <div className="modal-backdrop fixed inset-0 z-50 flex items-center justify-center bg-black/30 px-4">
      <div className="modal-panel relative max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-xl border border-ink-border bg-white p-8 shadow-card">
        <button
          type="button"
          aria-label="閉じる"
          onClick={onDismiss}
          className="pressable absolute right-4 top-4 inline-flex h-8 w-8 items-center justify-center rounded-full text-ink-muted hover:bg-ink-surface"
        >
          <X size={16} />
        </button>

        <h2 className="text-lg font-medium tracking-tight">あなたのことを教えてください</h2>
        <p className="mt-1 text-xs text-ink-muted">
          応答スタイルを合わせるための簡単なアンケートです。スキップしても利用できます。
        </p>

        <section className="mt-6 space-y-3">
          <h3 className="text-xs font-medium text-ink-muted">経験レベル</h3>
          <div className="grid gap-2">
            {LEVEL_OPTIONS.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => setLevel(opt.value)}
                className={`pressable rounded-md border px-3 py-2 text-left text-sm ${
                  level === opt.value
                    ? 'border-ink-text bg-ink-text text-white'
                    : 'border-ink-border bg-white text-ink-text hover:bg-ink-surface'
                }`}
              >
                <div className="font-medium">{opt.label}</div>
                <div
                  className={`mt-0.5 text-xs ${
                    level === opt.value ? 'text-white/80' : 'text-ink-muted'
                  }`}
                >
                  {opt.description}
                </div>
              </button>
            ))}
          </div>
        </section>

        <section className="mt-6 space-y-3">
          <h3 className="text-xs font-medium text-ink-muted">役割（任意）</h3>
          <select
            value={role}
            onChange={(e) => setRole(e.target.value as UserRole | '')}
            className="w-full rounded-md border border-ink-border bg-white px-3 py-2 text-sm transition-colors focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
          >
            <option value="">選択しない</option>
            {ROLE_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </section>

        <section className="mt-6 space-y-3">
          <h3 className="text-xs font-medium text-ink-muted">
            普段使う AI コーディングツール（複数選択可）
          </h3>
          <ChipGroup options={AI_CODING_TOOL_OPTIONS} selected={tools} setSelected={setTools} />
        </section>

        <section className="mt-6 space-y-3">
          <h3 className="text-xs font-medium text-ink-muted">
            関心テーマ（複数選択可）
          </h3>
          <ChipGroup options={INTEREST_TOPIC_OPTIONS} selected={topics} setSelected={setTopics} />
        </section>

        <div className="mt-8 flex items-center justify-end gap-3">
          <button
            type="button"
            onClick={onDismiss}
            className="pressable rounded-md border border-ink-border bg-white px-4 py-2 text-xs text-ink-text hover:bg-ink-surface"
          >
            スキップ
          </button>
          <button
            type="button"
            onClick={submit}
            className="pressable rounded-md bg-ink-text px-4 py-2 text-xs font-medium text-white hover:bg-black"
          >
            保存する
          </button>
        </div>
      </div>
    </div>
  )
}

interface ChipGroupProps {
  options: { value: string; label: string }[]
  selected: string[]
  setSelected: (next: string[]) => void
}

function ChipGroup({ options, selected, setSelected }: ChipGroupProps) {
  const toggle = (value: string) => {
    if (selected.includes(value)) {
      setSelected(selected.filter((v) => v !== value))
    } else {
      setSelected([...selected, value])
    }
  }
  return (
    <div className="flex flex-wrap gap-2">
      {options.map((opt) => {
        const active = selected.includes(opt.value)
        return (
          <button
            key={opt.value}
            type="button"
            onClick={() => toggle(opt.value)}
            className={`pressable rounded-full border px-3 py-1 text-xs ${
              active
                ? 'border-ink-text bg-ink-text text-white'
                : 'border-ink-border bg-white text-ink-text hover:bg-ink-surface'
            }`}
          >
            {opt.label}
          </button>
        )
      })}
    </div>
  )
}
