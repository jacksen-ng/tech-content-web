'use client'

import type { ButtonHTMLAttributes, ReactNode } from 'react'

type Variant = 'ghost' | 'outline' | 'solid'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant
  children: ReactNode
}

const VARIANT_CLASSES: Record<Variant, string> = {
  ghost:
    'p-2 text-ink-muted hover:text-black transition-colors disabled:opacity-40',
  outline:
    'border border-ink-border px-4 py-1.5 text-sm font-medium hover:bg-ink-sidebar transition-colors rounded-md disabled:opacity-40',
  solid:
    'bg-black text-white px-4 py-1.5 text-sm font-medium hover:bg-zinc-800 transition-colors rounded-md disabled:bg-ink-muted',
}

export function Button({
  variant = 'outline',
  className = '',
  children,
  ...rest
}: ButtonProps) {
  return (
    <button className={`${VARIANT_CLASSES[variant]} ${className}`} {...rest}>
      {children}
    </button>
  )
}
