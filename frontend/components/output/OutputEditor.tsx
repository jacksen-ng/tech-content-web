'use client'

import { useEffect, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { SourcesList } from './SourcesList'
import type { ChatSource } from '@/lib/types'

type Tab = 'edit' | 'preview'

interface OutputEditorProps {
  value: string
  onChange: (next: string) => void
  isStreaming: boolean
  sources: ChatSource[]
}

export function OutputEditor({ value, onChange, isStreaming, sources }: OutputEditorProps) {
  const [tab, setTab] = useState<Tab>('edit')

  useEffect(() => {
    if (isStreaming) {
      setTab('preview')
    }
  }, [isStreaming])

  const isEmpty = value.trim().length === 0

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
        {isStreaming && (
          <span className="inline-flex items-center gap-2 rounded-full bg-accent px-3 py-1 text-xs font-medium text-white">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-white opacity-75" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-white" />
            </span>
            生成中
          </span>
        )}
      </div>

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
