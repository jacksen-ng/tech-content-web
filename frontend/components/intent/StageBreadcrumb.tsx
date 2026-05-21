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
    <div className="flex items-center space-x-2 text-[10px] font-medium tracking-wide text-ink-muted mb-8">
      <span>ステージ:</span>
      <div className="flex items-center space-x-3">
        {STAGES.map((s) => (
          <span
            key={s.key}
            className={`transition-colors ${
              s.key === current ? 'text-black' : 'opacity-40'
            }`}
          >
            {s.label}
          </span>
        ))}
      </div>
    </div>
  )
}
