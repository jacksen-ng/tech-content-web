'use client'

import { LogOut, Settings } from 'lucide-react'
import Link from 'next/link'
import { usePathname, useRouter } from 'next/navigation'
import { Button } from '@/components/ui/Button'
import { useSupabaseSession } from '@/hooks/useSupabaseSession'
import { NavTab } from './NavTab'

const TABS = [
  { label: 'Workspace', href: '/workspace' },
  { label: 'Library', href: '/library' },
  { label: 'Style Guide', href: '/style-guide' },
] as const

export function Navbar() {
  const pathname = usePathname()
  const router = useRouter()
  const { session, signOut } = useSupabaseSession()

  const handleSignOut = async () => {
    await signOut()
    router.replace('/')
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
