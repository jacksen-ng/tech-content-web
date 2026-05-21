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
    <div className="space-y-4">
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
            <div
              className={`max-w-[90%] rounded-md border px-3 py-2 text-sm leading-relaxed whitespace-pre-wrap ${
                isUser
                  ? 'border-black bg-black text-white'
                  : 'border-ink-border bg-zinc-50 text-ink-text'
              }`}
            >
              {message.content || '...'}
            </div>
            {switchedTo && (
              <div className="mt-1 text-[10px] text-ink-muted">
                {switchedTo === 'azure'
                  ? 'Gemini 上限により Azure OpenAI に切替'
                  : `${switchedTo} に切替`}
              </div>
            )}
            {propose && (
              <div className="mt-2 w-full max-w-[90%]">
                <PromptProposalCard
                  payload={propose}
                  status={message.proposeStatus ?? 'pending'}
                  onAccept={() => onAcceptPropose(message.id, propose)}
                  onDecline={() => onDeclinePropose(message.id)}
                />
              </div>
            )}
            {sources.length > 0 && (
              <div className="mt-1 max-w-[90%]">
                <MessageSources sources={sources} />
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
