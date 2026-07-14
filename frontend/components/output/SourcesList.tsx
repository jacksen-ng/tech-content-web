'use client'

import { AvailabilityBadge } from '@/components/output/MessageSources'
import type { ChatSource } from '@/lib/types'

interface SourcesListProps {
  sources: ChatSource[]
}

export function SourcesList({ sources }: SourcesListProps) {
  if (sources.length === 0) return null
  return (
    <section className="mt-12 rounded-2xl border border-app-line bg-ink-surface/70 p-6">
      <h3 className="text-xs font-medium tracking-wide text-ink-muted">
        参考にした情報
      </h3>
      <ul className="mt-3 space-y-2">
        {sources.map((s, i) => (
          <li key={`${s.url}-${i}`} className="text-sm">
            <a
              href={s.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-ink-text hover:underline"
            >
              {s.title}
            </a>
            <span className="ml-2 text-xs uppercase tracking-wide text-ink-muted">
              {s.publisher}
            </span>
            {s.availability && (
              <span className="ml-2 inline-block align-middle">
                <AvailabilityBadge value={s.availability} />
              </span>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}
