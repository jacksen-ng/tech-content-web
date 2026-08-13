import { Suspense } from 'react'
import { AuthCallback } from '@/components/auth/AuthCallback'

export default function AuthCallbackPage() {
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
