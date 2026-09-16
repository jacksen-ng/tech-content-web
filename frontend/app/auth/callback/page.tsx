import { Suspense } from 'react'
import { AuthCallback } from '@/components/auth/AuthCallback'
import { MagicLinkCallback } from '@/components/auth/MagicLinkCallback'

export const dynamic = 'force-dynamic'

export default function AuthCallbackPage() {
  if (process.env.AUTH_MODE === 'better-auth') return <MagicLinkCallback />
  return (
    <Suspense
      fallback={
        <main className="flex min-h-screen items-center justify-center bg-ink-bg px-6">
          <p className="text-sm text-ink-muted">ログインしています…</p>
        </main>
      }
    >
      <AuthCallback />
    </Suspense>
  )
}
