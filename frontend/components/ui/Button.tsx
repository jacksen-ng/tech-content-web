'use client'

import type { ButtonHTMLAttributes, ReactNode } from 'react'

type Variant = 'ghost' | 'outline' | 'solid'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant
  children: ReactNode
}

const BASE =
  'pressable focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/30 focus-visible:ring-offset-2 disabled:opacity-40'

const VARIANT_CLASSES: Record<Variant, string> = {
  ghost: 'rounded-full p-2 text-ink-muted hover:bg-white hover:text-ink-text',
  outline:
    'rounded-full border border-ink-border bg-white px-4 py-2 text-sm font-medium shadow-sm hover:border-ink-text/20 hover:bg-ink-surface',
  solid:
    'rounded-full bg-ink-text px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-black disabled:bg-ink-muted',
}

export function Button({
  variant = 'outline',
  className = '',
  children,
  ...rest
}: ButtonProps) {
  return (
    <button className={`${BASE} ${VARIANT_CLASSES[variant]} ${className}`} {...rest}>
      {children}
    </button>
  )
}
