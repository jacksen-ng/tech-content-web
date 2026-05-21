'use client'

import { Send } from 'lucide-react'
import { useState } from 'react'

interface IntentTextareaProps {
  isStreaming: boolean
  onSubmit: (value: string) => void
}

export function IntentTextarea({ isStreaming, onSubmit }: IntentTextareaProps) {
  const [value, setValue] = useState('')

  const handleSubmit = () => {
    const trimmed = value.trim()
    if (!trimmed || isStreaming) return
    onSubmit(trimmed)
    setValue('')
  }

  return (
    <div className="relative">
      <textarea
        placeholder="入力してください…"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        disabled={isStreaming}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
            e.preventDefault()
            handleSubmit()
          }
        }}
        className="w-full h-48 rounded-md border border-ink-border p-4 text-sm focus:outline-none focus:ring-1 focus:ring-black resize-none disabled:opacity-60"
      />
      <div className="absolute bottom-4 right-4">
        <button
          onClick={handleSubmit}
          disabled={isStreaming || !value.trim()}
          aria-label="送信"
          className="inline-flex items-center gap-1 rounded-full bg-black px-3 py-2 text-xs font-medium text-white transition-colors hover:bg-zinc-800 disabled:bg-ink-muted"
        >
          <Send size={14} />
          <span>送信</span>
        </button>
      </div>
    </div>
  )
}
