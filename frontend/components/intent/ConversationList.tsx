'use client'

import { MessageSources } from '@/components/output/MessageSources'
import type { ChatMessage, ProposePayload } from '@/lib/types'
import { PromptProposalCard } from './PromptProposalCard'

interface ConversationListProps {
  messages: ChatMessage[]
  onAcceptPropose: (messageId: string, payload: ProposePayload) => void
  onDeclinePropose: (messageId: string) => void
}

export function ConversationList({
  messages,
  onAcceptPropose,
  onDeclinePropose,
}: ConversationListProps) {
  return (
    <div className="space-y-5">
      {messages.map((message) => {
        const isUser = message.role === 'user'
        const sources = !isUser ? message.sources ?? [] : []
        const propose = !isUser ? message.propose : undefined
        const switchedTo = !isUser ? message.providerSwitchedTo : undefined
        return (
          <div
            key={message.id}
            className={`flex flex-col ${isUser ? 'items-end' : 'items-start'}`}
          >
            <span className="mb-1 text-xs font-medium text-ink-muted">
              {isUser ? 'あなた' : 'アシスタント'}
            </span>
            <div
              className={`max-w-[92%] whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                isUser
                  ? 'rounded-tr-sm bg-ink-text text-white'
                  : 'rounded-tl-sm border border-app-line bg-white text-ink-text shadow-sm'
              }`}
            >
              {message.content || '...'}
            </div>
            {switchedTo && (
              <div className="mt-1 text-xs text-ink-muted">
                {switchedTo === 'openai'
                  ? 'Gemini 上限により OpenAI に切替'
                  : `${switchedTo} に切替`}
              </div>
            )}
            {propose && (
              <div className="mt-2 w-full max-w-[92%]">
                <PromptProposalCard
                  payload={propose}
                  status={message.proposeStatus ?? 'pending'}
                  onAccept={() => onAcceptPropose(message.id, propose)}
                  onDecline={() => onDeclinePropose(message.id)}
                />
              </div>
            )}
            {sources.length > 0 && (
              <div className="mt-1 max-w-[92%]">
                <MessageSources sources={sources} />
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
