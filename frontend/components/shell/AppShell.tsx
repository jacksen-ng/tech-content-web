'use client'

import { usePathname } from 'next/navigation'
import { Navbar } from '@/components/shell/Navbar'

const BARE_ROUTES = new Set(['/', '/research', '/login', '/auth/callback'])

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()

  if (BARE_ROUTES.has(pathname)) {
    return children
  }

  return (
    <div className="app-shell">
      <Navbar />
      <div className="app-content">{children}</div>
    </div>
  )
}
