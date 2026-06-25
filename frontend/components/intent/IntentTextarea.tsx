'use client'

import { Send } from 'lucide-react'
import { useState } from 'react'

interface IntentTextareaProps {
  isStreaming: boolean
  onSubmit: (value: string) => void
  initialValue?: string
}

export function IntentTextarea({ isStreaming, onSubmit, initialValue = '' }: IntentTextareaProps) {
  const [value, setValue] = useState(initialValue)

  const handleSubmit = () => {
    const trimmed = value.trim()
    if (!trimmed || isStreaming) return
    onSubmit(trimmed)
    setValue('')
  }

  return (
    <div>
      <div className="relative">
        <textarea
          autoFocus
          placeholder="書きたいテーマを入力…"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          disabled={isStreaming}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
              e.preventDefault()
              handleSubmit()
            }
          }}
          className="w-full h-40 resize-none rounded-lg border border-ink-border bg-white p-4 text-sm leading-relaxed transition-colors focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-60"
        />
        <div className="absolute bottom-3 right-3">
          <button
            onClick={handleSubmit}
            disabled={isStreaming || !value.trim()}
            aria-label="送信"
            className="inline-flex items-center gap-1.5 rounded-full bg-ink-text px-4 py-2 text-xs font-medium text-white transition-colors hover:bg-black disabled:bg-ink-muted disabled:opacity-60"
          >
            <Send size={14} />
            <span>送信</span>
          </button>
        </div>
      </div>
      <p className="mt-2 text-xs text-ink-muted">Cmd / Ctrl + Enter で送信</p>
    </div>
  )
}
