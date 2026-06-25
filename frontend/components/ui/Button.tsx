'use client'

import type { ButtonHTMLAttributes, ReactNode } from 'react'

type Variant = 'ghost' | 'outline' | 'solid'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant
  children: ReactNode
}

const BASE =
  'transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/30 disabled:opacity-40'

const VARIANT_CLASSES: Record<Variant, string> = {
  ghost: 'rounded-md p-2 text-ink-muted hover:bg-ink-surface hover:text-ink-text',
  outline:
    'rounded-md border border-ink-border px-4 py-1.5 text-sm font-medium hover:bg-ink-surface',
  solid:
    'rounded-md bg-ink-text px-4 py-1.5 text-sm font-medium text-white hover:bg-black disabled:bg-ink-muted',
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
