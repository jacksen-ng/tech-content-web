'use client'

import { LogOut, Settings } from 'lucide-react'
import { useState } from 'react'
import Link from 'next/link'
import { usePathname, useRouter } from 'next/navigation'
import { Button } from '@/components/ui/Button'
import { useAuthSession } from '@/hooks/useAuthSession'
import { NavTab } from './NavTab'

const TABS = [
  { label: 'Workspace', href: '/workspace' },
  { label: 'Library', href: '/library' },
  { label: 'Style Guide', href: '/style-guide' },
] as const

export function Navbar() {
  const pathname = usePathname()
  const router = useRouter()
  const { session, signOut } = useAuthSession()
  const [signOutError, setSignOutError] = useState<string | null>(null)

  const handleSignOut = async () => {
    try {
      await signOut()
      setSignOutError(null)
      if (pathname !== '/workspace') router.replace('/')
    } catch {
      setSignOutError('ログアウトできませんでした。しばらくしてからお試しください。')
    }
  }

  const openSettings = () => {
    if (pathname === '/workspace') {
      window.dispatchEvent(new Event('open-onboarding'))
      return
    }
    router.push('/workspace?settings=1')
  }

  return (
    <header className="app-navbar">
      <div className="flex items-center gap-8">
        <Link href="/" className="home-brand">
          <span className="home-brand-mark">T</span>
          <span>Tech Content</span>
        </Link>
        <nav className="app-nav-tabs">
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
        {signOutError && <p role="alert" className="text-sm text-ink-text">{signOutError}</p>}
        <Button
          variant="ghost"
          className="app-settings-button"
          aria-label="設定"
          onClick={openSettings}
        >
          <Settings size={20} />
        </Button>
        {session && (
          <Button
            variant="ghost"
            className="app-settings-button"
            aria-label="ログアウト"
            onClick={handleSignOut}
          >
            <LogOut size={20} />
          </Button>
        )}
      </div>
    </header>
  )
}
