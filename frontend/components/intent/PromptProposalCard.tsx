'use client'

import { Check, Sparkles, X } from 'lucide-react'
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
  const pending = status === 'pending'

  return (
    <div
      className={`card-enter rounded-2xl border bg-white/90 p-4 text-xs ${
        pending
          ? 'border-accent/25 shadow-card'
          : 'border-ink-border opacity-60'
      }`}
    >
      <div className="flex items-center gap-1.5">
        <Sparkles size={13} className={pending ? 'text-accent' : 'text-ink-muted'} />
        <span className="font-medium text-ink-text">
          {status === 'accepted'
            ? '記事生成を開始しました'
            : status === 'declined'
              ? '提案を見送りました'
              : '完成記事を生成しますか？'}
        </span>
      </div>

      <div className="mt-2.5 space-y-1.5 text-ink-muted">
        <Row label="トピック" value={payload.topic} />
        {payload.article_brief?.key_message && (
          <Row label="伝えたいこと" value={payload.article_brief.key_message} />
        )}
        {payload.article_brief?.content_type && (
          <Row label="記事タイプ" value={payload.article_brief.content_type} />
        )}
        {payload.target_audience && <Row label="対象読者" value={payload.target_audience} />}
        {payload.angle && <Row label="切り口" value={payload.angle} />}
        {payload.article_brief?.reader_outcome && (
          <Row label="読後" value={payload.article_brief.reader_outcome} />
        )}
        {payload.article_brief?.tools_used?.length ? (
          <Row label="ツール" value={payload.article_brief.tools_used.join(', ')} />
        ) : null}
        {payload.article_brief?.code_strategy && (
          <Row label="コード" value={payload.article_brief.code_strategy} />
        )}
        {payload.article_brief?.visual_plan && (
          <Row label="図解" value={payload.article_brief.visual_plan} />
        )}
        {payload.outline && <Row label="構成案" value={payload.outline} truncate />}
      </div>

      {pending && (
        <div className="mt-3.5 flex items-center gap-2">
          <button
            type="button"
            onClick={onAccept}
            className="pressable inline-flex items-center gap-1 rounded-full bg-ink-text px-3.5 py-2 text-xs font-medium text-white shadow-sm hover:bg-black"
          >
            <Check size={12} />
            <span>はい</span>
          </button>
          <button
            type="button"
            onClick={onDecline}
            className="pressable inline-flex items-center gap-1 rounded-full border border-app-line bg-white px-3.5 py-2 text-xs font-medium text-ink-text hover:bg-ink-surface"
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
      <span className="shrink-0 text-xs font-medium text-ink-muted">{label}</span>
      <span
        className={`text-ink-text ${truncate ? 'line-clamp-2' : 'whitespace-pre-wrap'}`}
      >
        {value}
      </span>
    </div>
  )
}
