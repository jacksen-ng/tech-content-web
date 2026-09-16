'use client'

import { useEffect, useRef, useState } from 'react'
import Link from 'next/link'
import { useAuthSession } from '@/hooks/useAuthSession'
import { notifyAuthChange } from '@/lib/auth-session'
import { Button } from '@/components/ui/Button'

export function MagicLinkCallback() {
  const token = useRef<string | null>(null)
  const captured = useRef(false)
  const initialState = useRef<'confirm' | 'failed' | 'legacy'>('failed')
  useAuthSession()
  const [state, setState] = useState<'loading' | 'confirm' | 'verifying' | 'failed' | 'legacy'>('loading')

  useEffect(() => {
    if (!captured.current) {
      captured.current = true
      const fragment = new URLSearchParams(window.location.hash.slice(1))
      const candidate = fragment.get('token')
      window.history.replaceState(null, '', '/auth/callback')
      if (candidate && /^[a-zA-Z]{32}$/.test(candidate)) {
        token.current = candidate
        initialState.current = 'confirm'
      } else {
        initialState.current = fragment.has('access_token') || fragment.has('error') ? 'legacy' : 'failed'
      }
    }
    const timer = window.setTimeout(() => setState(initialState.current), 0)
    return () => window.clearTimeout(timer)
  }, [])

  const confirm = async () => {
    if (state !== 'confirm' || !token.current) return
    setState('verifying')
    try {
      const response = await fetch('/api/auth/magic-link/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-TCW-Action': '1' },
        body: JSON.stringify({ token: token.current }),
        signal: AbortSignal.timeout(15000),
      })
      token.current = null
      if (!response.ok) throw new Error('Verification failed')
      notifyAuthChange()
      window.location.replace('/workspace')
    } catch {
      token.current = null
      setState('failed')
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-ink-bg px-6">
      <div className="flex w-full max-w-sm flex-col gap-4">
        {(state === 'confirm' || state === 'verifying') && (
          <>
            <h1 className="text-2xl font-semibold text-ink-text">ログイン</h1>
            <p className="text-sm text-ink-muted">このメールを受け取ったアカウントでログインします。</p>
            <p className="text-sm text-ink-muted">別のアカウントでログインすると、編集中の内容は自動では引き継がれません。先に内容を保存してください。</p>
            <Button onClick={confirm} disabled={state === 'verifying'}>{state === 'verifying' ? 'ログインしています…' : 'ログインする'}</Button>
          </>
        )}
        {state === 'loading' && <p role="status">読み込み中…</p>}
        {(state === 'failed' || state === 'legacy') && (
          <>
            <p role="alert" className="text-sm text-ink-text">{state === 'legacy' ? 'ログイン方法が更新されました。新しいログインリンクを送信してください。' : 'このリンクは無効か、有効期限が切れています。新しいリンクを送信してください。'}</p>
            <Link href="/login" className="text-sm text-accent underline">ログイン画面に戻る</Link>
          </>
        )}
      </div>
    </main>
  )
}
