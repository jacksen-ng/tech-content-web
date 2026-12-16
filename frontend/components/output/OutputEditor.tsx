'use client'

import { CircleAlert, Copy, RefreshCw, Save } from 'lucide-react'
import { useEffect, useState } from 'react'
import { usePrefersReducedMotion } from '@/hooks/usePrefersReducedMotion'
import { ArticleMarkdown } from './ArticleMarkdown'
import { GenerationTimeline } from './GenerationTimeline'
import { SourcesList } from './SourcesList'
import type { ChatSource, GenerationPhase, WorkflowKind } from '@/lib/types'

const TIMELINE_HOLD_MS = 900

type Tab = 'edit' | 'preview'

interface OutputEditorProps {
  value: string
  onChange: (next: string) => void
  isStreaming: boolean
  actionLabel?: string | null
  sources: ChatSource[]
  phases?: GenerationPhase[]
  workflow?: WorkflowKind | null
  onCopy?: () => void
  onSave?: () => void
  onRegenerate?: (feedback: string) => void
  saveStatus?: string | null
  compareOriginal?: string | null
}

export function OutputEditor({
  value,
  onChange,
  isStreaming,
  actionLabel,
  sources,
  phases = [],
  workflow = null,
  onCopy,
  onSave,
  onRegenerate,
  saveStatus,
  compareOriginal,
}: OutputEditorProps) {
  const [tab, setTab] = useState<Tab>('edit')
  const [feedback, setFeedback] = useState('')
  const reduce = usePrefersReducedMotion()

  useEffect(() => {
    if (isStreaming) {
      setTab('preview')
    }
  }, [isStreaming])

  const isEmpty = value.trim().length === 0
  const canAct = !isStreaming && !isEmpty

  const contentDone = phases.some((p) => p.agent === 'content' && p.state === 'done')
  const [holdElapsed, setHoldElapsed] = useState(false)
  useEffect(() => {
    if (!contentDone) {
      setHoldElapsed(false)
      return
    }
    const id = setTimeout(() => setHoldElapsed(true), TIMELINE_HOLD_MS)
    return () => clearTimeout(id)
  }, [contentDone])
  const showTimeline = isStreaming && (isEmpty || (contentDone && !holdElapsed))
  const notices =
    [...phases].reverse().find((p) => p.agent === 'content' && p.state === 'done')?.meta?.notices ?? []

  return (
    <div className="flex h-full flex-col">
      <div className="flex min-h-[64px] items-center justify-between border-b border-app-line px-7 py-3">
        <div className="inline-flex rounded-xl bg-black/[0.045] p-1">
          <TabButton
            label="編集"
            active={tab === 'edit'}
            disabled={isStreaming}
            onClick={() => setTab('edit')}
          />
          <TabButton
            label="プレビュー"
            active={tab === 'preview'}
            disabled={false}
            onClick={() => setTab('preview')}
          />
        </div>
        <div className="flex items-center gap-2">
          {saveStatus && <span className="text-xs text-ink-muted">{saveStatus}</span>}
          <button
            type="button"
            onClick={onCopy}
            disabled={!canAct || !onCopy}
            className="pressable inline-flex items-center gap-1 rounded-full border border-app-line bg-white px-3 py-1.5 text-xs font-medium text-ink-text shadow-sm hover:bg-ink-surface disabled:opacity-40"
            title="コピー"
          >
            <Copy size={13} />
            <span>コピー</span>
          </button>
          <button
            type="button"
            onClick={onSave}
            disabled={!canAct || !onSave}
            className="pressable inline-flex items-center gap-1 rounded-full border border-app-line bg-white px-3 py-1.5 text-xs font-medium text-ink-text shadow-sm hover:bg-ink-surface disabled:opacity-40"
            title="下書きを保存"
          >
            <Save size={13} />
            <span>保存</span>
          </button>
          {isStreaming && (
            <span className="inline-flex items-center gap-2 rounded-full bg-accent px-3 py-1 text-xs font-medium text-white">
              <span className="relative flex h-2 w-2">
                {!reduce && (
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-white opacity-75" />
                )}
                <span className="relative inline-flex h-2 w-2 rounded-full bg-white" />
              </span>
              {actionLabel ?? '生成中'}
            </span>
          )}
        </div>
      </div>
      <div className="border-b border-app-line bg-ink-surface/45 px-7 py-3">
        <div className="flex items-center gap-2">
          <input
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            disabled={!canAct || !onRegenerate}
            placeholder="どのように変えたいですか？"
            className="min-w-0 flex-1 rounded-full border border-app-line bg-white px-4 py-2.5 text-xs text-ink-text shadow-inner focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-50"
          />
          <button
            type="button"
            onClick={() => {
              const trimmed = feedback.trim()
              if (!trimmed || !onRegenerate) return
              onRegenerate(trimmed)
              setFeedback('')
            }}
            disabled={!canAct || !feedback.trim() || !onRegenerate}
            className="pressable inline-flex items-center gap-1 rounded-full bg-ink-text px-4 py-2.5 text-xs font-medium text-white shadow-sm hover:bg-black disabled:bg-ink-muted disabled:opacity-50"
          >
            <RefreshCw size={13} />
            <span>再生成</span>
          </button>
        </div>
      </div>
      {!isStreaming && !isEmpty && notices.length > 0 && (
        <div className="space-y-1.5 border-b border-app-line bg-ink-surface/45 px-7 py-3">
          {notices.map((notice) => (
            <p key={notice} className="flex items-start gap-2 text-sm leading-relaxed text-ink-text">
              <CircleAlert size={16} className="mt-0.5 shrink-0 text-ink-muted" />
              <span>{notice}</span>
            </p>
          ))}
        </div>
      )}
      {compareOriginal && value.trim() && (
        <details className="border-b border-app-line bg-accent-soft/40 px-7 py-3">
          <summary className="cursor-pointer text-xs font-medium text-ink-text">
            元の本文と改善版を比較
          </summary>
          <div className="mt-3 grid grid-cols-2 gap-3 text-xs leading-relaxed">
            <div className="min-w-0 rounded-xl border border-app-line bg-ink-surface p-3.5">
              <div className="mb-2 font-medium text-ink-muted">元の本文</div>
              <pre className="max-h-48 overflow-auto whitespace-pre-wrap font-sans-jp text-ink-text">
                {compareOriginal}
              </pre>
            </div>
            <div className="min-w-0 rounded-xl border border-app-line bg-white p-3.5">
              <div className="mb-2 font-medium text-ink-muted">改善版</div>
              <pre className="max-h-48 overflow-auto whitespace-pre-wrap font-sans-jp text-ink-text">
                {value}
              </pre>
            </div>
          </div>
        </details>
      )}

      <div className="flex-1 overflow-y-auto bg-white/80">
        {tab === 'edit' ? (
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value)}
            disabled={isStreaming}
            placeholder="ここに直接 Markdown を書いてください。生成された記事もここに流れ込みます。"
            className="mx-auto block h-full min-h-[calc(100vh-230px)] w-full max-w-5xl resize-none border-0 bg-transparent px-10 py-10 font-editorial text-sm leading-[1.9] text-ink-text focus:outline-none disabled:opacity-60"
          />
        ) : (
          <div className="px-10 py-12">
            {showTimeline ? (
              <div className="mx-auto max-w-2xl">
                <GenerationTimeline phases={phases} workflow={workflow} />
              </div>
            ) : isEmpty ? (
              <div className="mx-auto max-w-2xl border-t border-app-line pt-8">
                <div className="app-page-eyebrow">EDITORIAL CANVAS</div>
                <p className="mt-4 max-w-lg text-sm leading-relaxed text-ink-muted">
                  右側はあなたの下書きエリアです。左で対話して提案を受け取るか、ここに直接書き始めてください。
                </p>
              </div>
            ) : (
              <div className="mx-auto max-w-2xl space-y-6">
                <div className="markdown-body leading-relaxed text-ink-text/90">
                  <ArticleMarkdown>{value}</ArticleMarkdown>
                </div>
                <SourcesList sources={sources} />
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

interface TabButtonProps {
  label: string
  active: boolean
  disabled: boolean
  onClick: () => void
}

function TabButton({ label, active, disabled, onClick }: TabButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className={`pressable rounded-lg px-3.5 py-1.5 text-xs font-medium ${
        active
          ? 'bg-white text-ink-text shadow-sm'
          : 'text-ink-muted hover:text-ink-text disabled:opacity-50'
      }`}
    >
      {label}
    </button>
  )
}
