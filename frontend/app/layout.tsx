import type { Metadata } from 'next'
import { Lora, Noto_Serif_JP } from 'next/font/google'
import { AppShell } from '@/components/shell/AppShell'
import './globals.css'

const lora = Lora({
  subsets: ['latin'],
  variable: '--font-lora',
  display: 'swap',
})

const notoSerifJp = Noto_Serif_JP({
  variable: '--font-noto-serif-jp',
  display: 'swap',
  preload: false,
})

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
    <html lang="ja" className={`${lora.variable} ${notoSerifJp.variable}`}>
      <body className="antialiased">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  )
}
