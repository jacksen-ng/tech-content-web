'use client'

import type { Stage } from '@/lib/types'

const STAGES: { key: Stage; label: string }[] = [
  { key: 'Gather', label: 'ギャザー' },
  { key: 'Intent', label: 'インテント' },
  { key: 'Draft', label: 'ドラフト' },
]

interface StageBreadcrumbProps {
  current: Stage
}

export function StageBreadcrumb({ current }: StageBreadcrumbProps) {
  return (
    <div className="flex items-center gap-2 text-xs font-medium text-ink-muted">
      {STAGES.map((s, i) => (
        <div key={s.key} className="flex items-center gap-2">
          {i > 0 && <span className="text-ink-border">/</span>}
          <span
            className={`transition-colors ${
              s.key === current ? 'text-accent' : 'text-ink-muted/50'
            }`}
          >
            {s.label}
          </span>
        </div>
      ))}
    </div>
  )
}
