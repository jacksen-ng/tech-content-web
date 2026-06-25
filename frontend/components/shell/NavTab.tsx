'use client'

import Link from 'next/link'
import { motion } from 'motion/react'

interface NavTabProps {
  label: string
  href: string
  isActive: boolean
}

export function NavTab({ label, href, isActive }: NavTabProps) {
  return (
    <Link
      href={href}
      className={`relative py-1 text-sm font-medium transition-colors hover:text-ink-text ${
        isActive ? 'text-ink-text' : 'text-ink-muted'
      }`}
    >
      {label}
      {isActive && (
        <motion.div
          layoutId="activeTab"
          className="absolute -bottom-[22px] left-0 h-[2px] w-full bg-accent"
        />
      )}
    </Link>
  )
}
