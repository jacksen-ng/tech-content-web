'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/Button'
import { getSupabase, isSupabaseConfigured, safeRedirect } from '@/lib/supabase'

type Status = 'idle' | 'submitting' | 'sent' | 'error' | 'throttled'

const MESSAGES = {
  title: 'ログイン',
  description: 'メールアドレスを入力すると、ログイン用のリンクをお送りします。',
  emailLabel: 'メールアドレス',
  submit: 'ログインリンクを送信',
  submitting: '送信中…',
  sentHeading: 'メールを送信しました',
  sentBody: '受信箱のリンクを開いて、ログインを続けてください。',
  resend: '別のアドレスで送信',
  sendError: '送信に失敗しました。しばらくしてからもう一度お試しください。',
  throttled: '送信回数の上限に達しました。しばらく待ってからお試しください。',
  unconfigured: 'ログイン機能が設定されていません。',
} as const

/**
 * The `redirect` query param is read at submit time from
 * window.location rather than through useSearchParams, which would opt
 * this whole subtree out of prerendering and make the form appear only
 * after hydration. The value is not needed before submit.
 */
function redirectParam(): string {
  return safeRedirect(new URLSearchParams(window.location.search).get('redirect'))
}

export function LoginForm({ mode = 'supabase' }: { mode?: 'supabase' | 'better-auth' }) {
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState<Status>('idle')

  const configured = mode === 'better-auth' || isSupabaseConfigured()
  const isSubmitting = status === 'submitting'
  const canSubmit = configured && !isSubmitting && email.trim().length > 0

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!canSubmit) return

    setStatus('submitting')
    if (mode === 'better-auth') {
      try {
        const response = await fetch('/api/auth/magic-link/request', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-TCW-Action': '1' },
          body: JSON.stringify({ email: email.trim() }),
          signal: AbortSignal.timeout(15000),
        })
        setStatus(response.ok ? 'sent' : response.status === 429 ? 'throttled' : 'error')
      } catch {
        setStatus('error')
      }
      return
    }
    const redirectTo = redirectParam()
    const callback = `${window.location.origin}/auth/callback?redirect=${encodeURIComponent(redirectTo)}`

    const { error } = await getSupabase().auth.signInWithOtp({
      email: email.trim(),
      options: { emailRedirectTo: callback, shouldCreateUser: true },
    })

    if (error) {
      setStatus(error.status === 429 ? 'throttled' : 'error')
      return
    }
    setStatus('sent')
  }

  if (status === 'sent') {
    return (
      <div className="flex flex-col gap-3">
        <h1 className="text-2xl font-semibold text-ink-text">{MESSAGES.sentHeading}</h1>
        <p className="text-sm text-ink-muted">{MESSAGES.sentBody}</p>
        <p className="text-sm font-medium text-ink-text">{email}</p>
        <div className="pt-2">
          <Button variant="outline" onClick={() => setStatus('idle')}>
            {MESSAGES.resend}
          </Button>
        </div>
      </div>
    )
  }

  return (
    <form className="flex flex-col gap-5" onSubmit={handleSubmit} noValidate={false}>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-semibold text-ink-text">{MESSAGES.title}</h1>
        <p className="text-sm text-ink-muted">{MESSAGES.description}</p>
      </div>

      <div className="flex flex-col gap-2">
        <label className="text-sm font-medium text-ink-text" htmlFor="login-email">
          {MESSAGES.emailLabel}
        </label>
        <input
          id="login-email"
          className="field-input"
          type="email"
          name="email"
          required
          autoFocus
          autoComplete="email"
          placeholder="you@example.com"
          value={email}
          disabled={isSubmitting}
          onChange={(event) => setEmail(event.target.value)}
        />
      </div>

      {!configured && <p className="text-sm text-red-600">{MESSAGES.unconfigured}</p>}
      {status === 'error' && <p className="text-sm text-red-600">{MESSAGES.sendError}</p>}
      {status === 'throttled' && <p className="text-sm text-red-600">{MESSAGES.throttled}</p>}

      <Button variant="solid" type="submit" disabled={!canSubmit}>
        {isSubmitting ? MESSAGES.submitting : MESSAGES.submit}
      </Button>
    </form>
  )
}
