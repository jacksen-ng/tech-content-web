'use client'

import { usePathname } from 'next/navigation'
import { Navbar } from '@/components/shell/Navbar'

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()

  if (pathname === '/' || pathname === '/research') {
    return children
  }

  return (
    <div className="app-shell">
      <Navbar />
      <div className="app-content">{children}</div>
    </div>
  )
}
