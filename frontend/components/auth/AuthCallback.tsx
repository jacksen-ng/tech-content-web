'use client'

/**
 * Completes an implicit-flow sign-in.
 *
 * The Supabase client parses the access token out of the URL fragment on
 * init (detectSessionInUrl), so this component only has to wait for the
 * session to appear and then leave. `router.replace` is deliberate: it
 * drops the fragment-bearing URL from history instead of leaving a
 * token in the back stack.
 */

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { useRouter, useSearchParams } from 'next/navigation'
import { useSupabaseSession } from '@/hooks/useSupabaseSession'
import { safeRedirect } from '@/lib/supabase'

const PENDING = 'ログインしています…'
const FAILED = 'ログインに失敗しました。'
const BACK = 'ログイン画面に戻る'
const GRACE_MS = 6000

export function AuthCallback() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { session } = useSupabaseSession()
  const [timedOut, setTimedOut] = useState(false)

  const target = safeRedirect(searchParams.get('redirect'))
  const failed = searchParams.get('error') !== null || timedOut

  useEffect(() => {
    if (session) router.replace(target)
  }, [session, target, router])

  useEffect(() => {
    const timer = window.setTimeout(() => setTimedOut(true), GRACE_MS)
    return () => window.clearTimeout(timer)
  }, [])

  if (failed && !session) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-4 bg-ink-bg px-6">
        <p className="text-sm text-ink-text">{FAILED}</p>
        <Link href="/login" className="text-sm font-medium text-accent underline">
          {BACK}
        </Link>
      </main>
    )
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-ink-bg px-6">
      <p className="text-sm text-ink-muted">{PENDING}</p>
    </main>
  )
}
