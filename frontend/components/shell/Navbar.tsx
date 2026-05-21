'use client'

import { Settings } from 'lucide-react'
import { usePathname } from 'next/navigation'
import { Button } from '@/components/ui/Button'
import { NavTab } from './NavTab'

const TABS = [
  { label: 'ワークスペース', href: '/' },
  { label: 'ライブラリ', href: '/library' },
  { label: 'スタイルガイド', href: '/style-guide' },
] as const

export function Navbar() {
  const pathname = usePathname()

  return (
    <header className="flex items-center justify-between border-b border-ink-border px-8 py-4">
      <div className="flex items-center space-x-12">
        <h1 className="font-display text-xl font-bold italic">Tech Content</h1>
        <nav className="flex space-x-8">
          {TABS.map((tab) => (
            <NavTab
              key={tab.href}
              label={tab.label}
              href={tab.href}
              isActive={tab.href === pathname}
            />
          ))}
        </nav>
      </div>

      <div className="flex items-center">
        <Button
          variant="ghost"
          aria-label="設定"
          onClick={() => window.dispatchEvent(new Event('open-onboarding'))}
        >
          <Settings size={20} />
        </Button>
      </div>
    </header>
  )
}
