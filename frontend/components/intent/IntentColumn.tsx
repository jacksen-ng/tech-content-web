'use client'

import { useState } from 'react'
import type { ChatMessage, LlmProvider, ProposePayload, Stage } from '@/lib/types'
import { useStickyAutoscroll } from '@/hooks/useStickyAutoscroll'
import { ConversationList } from './ConversationList'
import { IntentTextarea } from './IntentTextarea'

interface IntentColumnProps {
  stage: Stage
  conversation: ChatMessage[]
  isStreaming: boolean
  provider: LlmProvider
  onProviderChange: (next: LlmProvider) => void
  onSubmit: (value: string) => void
  onAcceptPropose: (messageId: string, payload: ProposePayload) => void
  onDeclinePropose: (messageId: string) => void
}

const PROVIDER_OPTIONS: { value: LlmProvider; label: string }[] = [
  { value: 'openai', label: 'GPT' },
  { value: 'claude', label: 'Claude' },
]

const QUICK_STARTS = [
  'Claude Code の使い方を解説する記事',
  'Cursor で開発を高速化するコツ',
  'AI コーディングの始め方（入門）',
]

export function IntentColumn({
  conversation,
  isStreaming,
  provider,
  onProviderChange,
  onSubmit,
  onAcceptPropose,
  onDeclinePropose,
}: IntentColumnProps) {
  const hasConversation = conversation.length > 0
  const lastMessage = conversation[conversation.length - 1]
  const conversationTrigger = `${conversation.length}-${lastMessage ? lastMessage.content.length : 0}`
  const { containerRef, handleScroll } = useStickyAutoscroll<HTMLDivElement>(conversationTrigger)

  const [seedValue, setSeedValue] = useState('')
  const [seedKey, setSeedKey] = useState(0)
  const fillSeed = (topic: string) => {
    setSeedValue(topic)
    setSeedKey((k) => k + 1)
  }

  return (
    <div className="flex h-full w-[400px] flex-shrink-0 flex-col border-r border-ink-border bg-white">
      <div className="border-b border-ink-border px-8 py-5">
        <h2 className="text-base font-semibold tracking-tight text-ink-text">
          下書きアシスタント
        </h2>
      </div>

      <div
        ref={containerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto px-8 py-6"
      >
        {hasConversation ? (
          <ConversationList
            messages={conversation}
            onAcceptPropose={onAcceptPropose}
            onDeclinePropose={onDeclinePropose}
          />
        ) : (
          <div className="space-y-6">
            <p className="text-sm leading-relaxed text-ink-muted">
              まず書きたいテーマを話しかけてください。やり取りの中で、記事化できそうになったら生成の提案が出ます。
            </p>
            <div className="space-y-2">
              <h3 className="text-xs font-medium text-ink-muted">例えば</h3>
              <div className="flex flex-col gap-2">
                {QUICK_STARTS.map((topic) => (
                  <button
                    key={topic}
                    type="button"
                    onClick={() => fillSeed(topic)}
                    disabled={isStreaming}
                    className="rounded-lg border border-ink-border bg-ink-surface px-3 py-2 text-left text-sm text-ink-text transition-colors hover:border-accent hover:bg-accent-soft disabled:opacity-50"
                  >
                    {topic}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="border-t border-ink-border px-8 py-5">
        <IntentTextarea
          key={seedKey}
          isStreaming={isStreaming}
          onSubmit={onSubmit}
          initialValue={seedValue}
        />
        <div className="mt-3 flex items-center justify-between">
          <span className="text-xs text-ink-muted">モデル</span>
          <div className="flex gap-1">
            {PROVIDER_OPTIONS.map((opt) => {
              const active = opt.value === provider
              return (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => onProviderChange(opt.value)}
                  disabled={isStreaming}
                  className={`rounded-md border px-2.5 py-1 text-xs transition-colors ${
                    active
                      ? 'border-ink-text bg-ink-text text-white'
                      : 'border-ink-border bg-white text-ink-muted hover:border-ink-text'
                  } ${isStreaming ? 'cursor-not-allowed opacity-50' : ''}`}
                >
                  {opt.label}
                </button>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}
