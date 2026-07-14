import type { Metadata } from 'next'
import { AppShell } from '@/components/shell/AppShell'
import './globals.css'

export const metadata: Metadata = {
  title: 'Tech Content',
  description: '技術ライターのためのエディトリアルワークスペース。',
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="ja">
      <body className="antialiased">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  )
}
