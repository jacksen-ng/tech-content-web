'use client'

import { Copy, RefreshCw, Save } from 'lucide-react'
import { useEffect, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { SourcesList } from './SourcesList'
import type { ChatSource } from '@/lib/types'

type Tab = 'edit' | 'preview'

interface OutputEditorProps {
  value: string
  onChange: (next: string) => void
  isStreaming: boolean
  actionLabel?: string | null
  sources: ChatSource[]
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
  onCopy,
  onSave,
  onRegenerate,
  saveStatus,
  compareOriginal,
}: OutputEditorProps) {
  const [tab, setTab] = useState<Tab>('edit')
  const [feedback, setFeedback] = useState('')

  useEffect(() => {
    if (isStreaming) {
      setTab('preview')
    }
  }, [isStreaming])

  const isEmpty = value.trim().length === 0
  const canAct = !isStreaming && !isEmpty

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between border-b border-ink-border px-8 py-3">
        <div className="inline-flex rounded-lg bg-ink-surface p-1">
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
            className="inline-flex items-center gap-1 rounded-md border border-ink-border bg-white px-2.5 py-1 text-xs font-medium text-ink-text transition-colors hover:bg-ink-surface disabled:opacity-40"
            title="コピー"
          >
            <Copy size={13} />
            <span>コピー</span>
          </button>
          <button
            type="button"
            onClick={onSave}
            disabled={!canAct || !onSave}
            className="inline-flex items-center gap-1 rounded-md border border-ink-border bg-white px-2.5 py-1 text-xs font-medium text-ink-text transition-colors hover:bg-ink-surface disabled:opacity-40"
            title="下書きを保存"
          >
            <Save size={13} />
            <span>保存</span>
          </button>
          {isStreaming && (
            <span className="inline-flex items-center gap-2 rounded-full bg-accent px-3 py-1 text-xs font-medium text-white">
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-white opacity-75" />
                <span className="relative inline-flex h-2 w-2 rounded-full bg-white" />
              </span>
              {actionLabel ?? '生成中'}
            </span>
          )}
        </div>
      </div>
      <div className="border-b border-ink-border px-8 py-3">
        <div className="flex items-center gap-2">
          <input
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            disabled={!canAct || !onRegenerate}
            placeholder="どのように変えたいですか？"
            className="min-w-0 flex-1 rounded-md border border-ink-border bg-white px-3 py-2 text-xs text-ink-text focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-50"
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
            className="inline-flex items-center gap-1 rounded-md bg-ink-text px-3 py-2 text-xs font-medium text-white transition-colors hover:bg-black disabled:bg-ink-muted disabled:opacity-50"
          >
            <RefreshCw size={13} />
            <span>再生成</span>
          </button>
        </div>
      </div>
      {compareOriginal && value.trim() && (
        <details className="border-b border-ink-border px-8 py-3">
          <summary className="cursor-pointer text-xs font-medium text-ink-text">
            元の本文と改善版を比較
          </summary>
          <div className="mt-3 grid grid-cols-2 gap-3 text-xs leading-relaxed">
            <div className="min-w-0 rounded-md border border-ink-border bg-ink-surface p-3">
              <div className="mb-2 font-medium text-ink-muted">元の本文</div>
              <pre className="max-h-48 overflow-auto whitespace-pre-wrap font-sans-jp text-ink-text">
                {compareOriginal}
              </pre>
            </div>
            <div className="min-w-0 rounded-md border border-ink-border bg-white p-3">
              <div className="mb-2 font-medium text-ink-muted">改善版</div>
              <pre className="max-h-48 overflow-auto whitespace-pre-wrap font-sans-jp text-ink-text">
                {value}
              </pre>
            </div>
          </div>
        </details>
      )}

      <div className="flex-1 overflow-y-auto bg-white">
        {tab === 'edit' ? (
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value)}
            disabled={isStreaming}
            placeholder="ここに直接 Markdown を書いてください。生成された記事もここに流れ込みます。"
            className="block h-full min-h-[calc(100vh-200px)] w-full resize-none border-0 bg-white px-8 py-8 font-mono text-sm leading-relaxed text-ink-text focus:outline-none disabled:opacity-60"
          />
        ) : (
          <div className="px-8 py-10">
            {isEmpty ? (
              <p className="text-sm leading-relaxed text-ink-muted">
                右側はあなたの下書きエリアです。左で対話して提案を受け取るか、ここに直接書き始めてください。
              </p>
            ) : (
              <div className="mx-auto max-w-2xl space-y-6">
                <div className="markdown-body leading-relaxed text-ink-text/90">
                  <ReactMarkdown>{value}</ReactMarkdown>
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
      className={`rounded-md px-3.5 py-1 text-xs font-medium transition-colors ${
        active
          ? 'bg-white text-ink-text shadow-sm'
          : 'text-ink-muted hover:text-ink-text disabled:opacity-50'
      }`}
    >
      {label}
    </button>
  )
}
