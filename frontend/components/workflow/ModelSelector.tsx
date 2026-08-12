'use client'

import { Check, ChevronDown } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import type { IconType } from 'react-icons'
import { BsOpenai } from 'react-icons/bs'
import { SiClaude } from 'react-icons/si'
import type { LlmProvider } from '@/lib/types'

type ModelOption = {
  value: LlmProvider
  label: string
  Icon: IconType
}

const OPTIONS: ModelOption[] = [
  { value: 'openai', label: 'OpenAI GPT-5.4 nano', Icon: BsOpenai },
  { value: 'claude', label: 'Claude Sonnet 5', Icon: SiClaude },
]

interface ModelSelectorProps {
  provider: LlmProvider
  onProviderChange: (provider: LlmProvider) => void
  disabled?: boolean
}

export function ModelSelector({ provider, onProviderChange, disabled = false }: ModelSelectorProps) {
  const [open, setOpen] = useState(false)
  const wrapRef = useRef<HTMLDivElement>(null)
  const menuRef = useRef<HTMLDivElement>(null)
  const triggerRef = useRef<HTMLButtonElement>(null)

  const active = OPTIONS.find((o) => o.value === provider) ?? OPTIONS[0]
  const ActiveIcon = active.Icon

  useEffect(() => {
    if (disabled) setOpen(false)
  }, [disabled])

  useEffect(() => {
    if (!open) return
    const onPointerDown = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) setOpen(false)
    }
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setOpen(false)
        triggerRef.current?.focus()
      }
    }
    document.addEventListener('mousedown', onPointerDown)
    document.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('mousedown', onPointerDown)
      document.removeEventListener('keydown', onKeyDown)
    }
  }, [open])

  useEffect(() => {
    if (!open) return
    const target =
      menuRef.current?.querySelector<HTMLButtonElement>('[data-active="true"]') ??
      menuRef.current?.querySelector<HTMLButtonElement>('button')
    target?.focus()
  }, [open])

  const select = (value: LlmProvider) => {
    if (disabled) return
    if (value !== provider) onProviderChange(value)
    setOpen(false)
    triggerRef.current?.focus()
  }

  return (
    <div ref={wrapRef} className="relative">
      <button
        ref={triggerRef}
        type="button"
        onClick={() => setOpen((v) => !v)}
        disabled={disabled}
        aria-haspopup="true"
        aria-expanded={open}
        className="pressable inline-flex items-center gap-1.5 rounded-full border border-ink-text bg-ink-text px-3 py-1.5 text-[11px] text-white shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/40 disabled:opacity-50"
      >
        <ActiveIcon size={13} />
        {active.label}
        <ChevronDown
          size={12}
          className={`text-white/70 transition-transform duration-200 ${open ? 'rotate-180' : ''}`}
        />
      </button>

      {open && (
        <div
          ref={menuRef}
          className="absolute right-0 bottom-full z-20 mb-2 w-max min-w-[200px] rounded-xl border border-app-line bg-white p-1 shadow-card"
        >
          {OPTIONS.map((opt) => {
            const OptIcon = opt.Icon
            const selected = opt.value === provider
            return (
              <button
                key={opt.value}
                type="button"
                aria-pressed={selected}
                data-active={selected ? 'true' : undefined}
                onClick={() => select(opt.value)}
                className={`grid w-full grid-cols-[14px_max-content_14px] items-center gap-2 rounded-lg px-2.5 py-2 text-xs text-ink-text focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/30 ${
                  selected ? 'bg-accent-soft' : 'hover:bg-ink-surface'
                }`}
              >
                <OptIcon size={14} />
                <span className="whitespace-nowrap">{opt.label}</span>
                <Check
                  size={14}
                  aria-hidden="true"
                  className={selected ? 'text-accent' : 'invisible'}
                />
              </button>
            )
          })}
        </div>
      )}
    </div>
  )
}
