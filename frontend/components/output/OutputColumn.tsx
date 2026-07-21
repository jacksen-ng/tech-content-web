'use client'

import type { ChatSource, GenerationPhase, WorkflowKind } from '@/lib/types'
import { OutputEditor } from './OutputEditor'

interface OutputColumnProps {
  value: string
  onChange: (next: string) => void
  isStreaming: boolean
  actionLabel?: string | null
  sources?: ChatSource[]
  phases?: GenerationPhase[]
  workflow?: WorkflowKind | null
  onCopy?: () => void
  onSave?: () => void
  onRegenerate?: (feedback: string) => void
  saveStatus?: string | null
  compareOriginal?: string | null
}

export function OutputColumn({
  value,
  onChange,
  isStreaming,
  actionLabel,
  sources = [],
  phases = [],
  workflow = null,
  onCopy,
  onSave,
  onRegenerate,
  saveStatus,
  compareOriginal,
}: OutputColumnProps) {
  return (
    <div className="flex min-w-0 flex-1 flex-col bg-white/90">
      <OutputEditor
        value={value}
        onChange={onChange}
        isStreaming={isStreaming}
        actionLabel={actionLabel}
        sources={sources}
        phases={phases}
        workflow={workflow}
        onCopy={onCopy}
        onSave={onSave}
        onRegenerate={onRegenerate}
        saveStatus={saveStatus}
        compareOriginal={compareOriginal}
      />
    </div>
  )
}
