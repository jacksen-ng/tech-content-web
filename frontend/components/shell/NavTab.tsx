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
      lang="en"
      className={`app-nav-tab ${
        isActive ? 'is-active' : ''
      }`}
    >
      {label}
      {isActive && (
        <motion.div
          layoutId="activeTab"
          className="app-nav-indicator"
        />
      )}
    </Link>
  )
}
