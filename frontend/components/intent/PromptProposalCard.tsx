'use client'

import { Check, X } from 'lucide-react'
import type { ProposePayload, ProposeStatus } from '@/lib/types'

interface PromptProposalCardProps {
  payload: ProposePayload
  status: ProposeStatus
  onAccept: () => void
  onDecline: () => void
}

export function PromptProposalCard({
  payload,
  status,
  onAccept,
  onDecline,
}: PromptProposalCardProps) {
  const dim = status !== 'pending'

  return (
    <div
      className={`rounded-md border bg-white p-3 text-xs transition-opacity ${
        dim ? 'border-ink-border opacity-60' : 'border-black'
      }`}
    >
      <div className="flex items-center justify-between">
        <span className="font-medium text-ink-text">
          {status === 'accepted'
            ? '記事を生成中…'
            : status === 'declined'
              ? '提案を見送りました'
              : '完成記事を生成しますか？'}
        </span>
      </div>

      <div className="mt-2 space-y-1 text-ink-muted">
        <Row label="トピック" value={payload.topic} />
        {payload.target_audience && <Row label="対象読者" value={payload.target_audience} />}
        {payload.angle && <Row label="切り口" value={payload.angle} />}
        {payload.outline && <Row label="構成案" value={payload.outline} truncate />}
      </div>

      {status === 'pending' && (
        <div className="mt-3 flex items-center gap-2">
          <button
            type="button"
            onClick={onAccept}
            className="inline-flex items-center gap-1 rounded-full bg-black px-3 py-1 text-xs font-medium text-white hover:bg-zinc-800"
          >
            <Check size={12} />
            <span>はい</span>
          </button>
          <button
            type="button"
            onClick={onDecline}
            className="inline-flex items-center gap-1 rounded-full border border-ink-border bg-white px-3 py-1 text-xs font-medium text-ink-text hover:bg-zinc-50"
          >
            <X size={12} />
            <span>いいえ</span>
          </button>
        </div>
      )}
    </div>
  )
}

interface RowProps {
  label: string
  value: string
  truncate?: boolean
}

function Row({ label, value, truncate }: RowProps) {
  return (
    <div className="flex gap-2">
      <span className="shrink-0 text-[10px] uppercase tracking-wide text-ink-muted">
        {label}
      </span>
      <span
        className={`text-ink-text ${truncate ? 'line-clamp-2' : 'whitespace-pre-wrap'}`}
      >
        {value}
      </span>
    </div>
  )
}
