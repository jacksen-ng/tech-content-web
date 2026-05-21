'use client'

import type { ChatMessage, LlmProvider, ProposePayload, Stage } from '@/lib/types'
import { useStickyAutoscroll } from '@/hooks/useStickyAutoscroll'
import { ConversationList } from './ConversationList'
import { StageBreadcrumb } from './StageBreadcrumb'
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
  { value: 'gemini', label: 'Gemini' },
  { value: 'azure', label: 'Azure' },
  { value: 'auto', label: '自動切替' },
]

export function IntentColumn({
  stage,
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

  return (
    <div className="flex h-full w-[400px] flex-shrink-0 flex-col border-r border-ink-border bg-white p-8">
      <StageBreadcrumb current={stage} />

      {!hasConversation && (
        <div className="mt-8 space-y-4">
          <div>
            <h4 className="text-[10px] font-medium tracking-wide text-ink-muted">
              編集者
            </h4>
            <p className="mt-2 text-lg font-medium">対話しながら下書きを作ります</p>
          </div>
        </div>
      )}

      <div
        ref={containerRef}
        onScroll={handleScroll}
        className={`${hasConversation ? 'mt-6' : 'mt-8'} flex-1 overflow-y-auto pr-1`}
      >
        {hasConversation ? (
          <ConversationList
            messages={conversation}
            onAcceptPropose={onAcceptPropose}
            onDeclinePropose={onDeclinePropose}
          />
        ) : (
          <p className="text-sm text-ink-muted">
            ここに対話が表示されます。通常の相談は「対話」、記事化したい時だけ「生成」を押してください。
          </p>
        )}
      </div>

      <div className="mt-6">
        <h4 className="mb-2 text-[10px] font-medium tracking-wide text-ink-muted">
          LLM プロバイダ
        </h4>
        <div className="mb-4 flex gap-1.5">
          {PROVIDER_OPTIONS.map((opt) => {
            const active = opt.value === provider
            return (
              <button
                key={opt.value}
                type="button"
                onClick={() => onProviderChange(opt.value)}
                disabled={isStreaming}
                className={`flex-1 rounded-md border px-2 py-1 text-[11px] transition ${
                  active
                    ? 'border-black bg-black text-white'
                    : 'border-ink-border bg-white text-ink-text hover:border-black'
                } ${isStreaming ? 'cursor-not-allowed opacity-50' : ''}`}
              >
                {opt.label}
              </button>
            )
          })}
        </div>
        <h4 className="mb-4 text-[10px] font-medium tracking-wide text-ink-muted">
          あなた
        </h4>
        <IntentTextarea isStreaming={isStreaming} onSubmit={onSubmit} />
      </div>
    </div>
  )
}
