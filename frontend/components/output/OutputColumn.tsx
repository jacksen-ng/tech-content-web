'use client'

import type { ChatSource } from '@/lib/types'
import { OutputEditor } from './OutputEditor'

interface OutputColumnProps {
  value: string
  onChange: (next: string) => void
  isStreaming: boolean
  sources?: ChatSource[]
}

export function OutputColumn({ value, onChange, isStreaming, sources = [] }: OutputColumnProps) {
  return (
    <div className="flex flex-1 flex-col bg-white">
      <OutputEditor
        value={value}
        onChange={onChange}
        isStreaming={isStreaming}
        sources={sources}
      />
    </div>
  )
}
