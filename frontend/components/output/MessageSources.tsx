'use client'

import type { Availability, ChatSource } from '@/lib/types'

interface MessageSourcesProps {
  sources: ChatSource[]
}

export function MessageSources({ sources }: MessageSourcesProps) {
  if (!sources.length) return null

  return (
    <details className="mt-3 text-xs text-ink-muted">
      <summary className="cursor-pointer select-none rounded-md border border-ink-border bg-white px-2 py-1 inline-block hover:bg-zinc-50">
        {sources.length} 件のソース
      </summary>
      <ul className="mt-2 space-y-2">
        {sources.map((src, idx) => (
          <li
            key={`${src.url}-${idx}`}
            className="rounded-md border border-ink-border bg-white px-3 py-2"
          >
            <a
              href={src.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-ink-text underline-offset-2 hover:underline"
            >
              {src.title || src.url}
            </a>
            <div className="mt-1 flex items-center gap-2 text-[10px] uppercase tracking-wide text-ink-muted">
              <span>{src.publisher}</span>
              {src.availability && <AvailabilityBadge value={src.availability} />}
              {src.published_at && <span>{formatDate(src.published_at)}</span>}
            </div>
          </li>
        ))}
      </ul>
    </details>
  )
}

export function AvailabilityBadge({ value }: { value: Availability }) {
  if (value === 'unknown') return null
  const className = badgeClass(value)
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-[1px] text-[10px] font-medium ${className}`}
    >
      {value}
    </span>
  )
}

function badgeClass(value: Availability): string {
  switch (value) {
    case 'public':
      return 'bg-zinc-100 text-ink-text'
    case 'preview':
      return 'bg-amber-100 text-amber-800'
    case 'restricted':
      return 'bg-red-100 text-red-800'
    default:
      return 'border border-ink-border text-ink-muted'
  }
}

function formatDate(raw: string): string {
  const t = Date.parse(raw)
  if (Number.isNaN(t)) return raw
  return new Date(t).toISOString().slice(0, 10)
}
