import type { Metadata } from 'next'
import { Navbar } from '@/components/shell/Navbar'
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
        <div className="flex h-screen w-full flex-col overflow-hidden bg-white">
          <Navbar />
          <div className="flex flex-1 overflow-hidden">{children}</div>
        </div>
      </body>
    </html>
  )
}
