'use client'

export type AppSession = { user: { id: string; email?: string } }
type AuthMode = 'supabase' | 'better-auth' | null
type Snapshot = {
  mode: AuthMode
  session: AppSession | null
  status: 'loading' | 'signed-in' | 'signed-out' | 'unavailable'
}

const initial: Snapshot = { mode: null, session: null, status: 'loading' }
let snapshot = initial
const listeners = new Set<() => void>()
let revision = 0
let pending: Promise<Snapshot> | undefined
let channel: BroadcastChannel | undefined
let legacySubscription: { unsubscribe: () => void } | undefined
let started = false

function publish(next: Snapshot) {
  snapshot = next
  for (const listener of listeners) listener()
}

export function authSnapshot() { return snapshot }
export function serverAuthSnapshot() { return initial }

export async function refreshAuth(): Promise<Snapshot> {
  if (pending) return pending
  const version = ++revision
  const operation = (async () => {
    try {
      const response = await fetch('/api/auth/session', { cache: 'no-store', credentials: 'same-origin', signal: AbortSignal.timeout(10000) })
      const mode = response.headers.get('x-tcw-auth-mode')
      if (mode !== 'supabase' && mode !== 'better-auth') throw new Error('Authentication unavailable')
      if (mode === 'supabase') {
        const { getSupabase, isSupabaseConfigured } = await import('./supabase')
        if (!isSupabaseConfigured()) throw new Error('Authentication unavailable')
        const client = getSupabase()
        if (!legacySubscription) {
          legacySubscription = client.auth.onAuthStateChange((_event, session) => {
            if (snapshot.mode === 'supabase') publish({ mode: 'supabase', session, status: session ? 'signed-in' : 'signed-out' })
          }).data.subscription
        }
        const { data, error } = await client.auth.getSession()
        if (error) throw error
        if (version === revision) publish({ mode, session: data.session, status: data.session ? 'signed-in' : 'signed-out' })
      } else {
        legacySubscription?.unsubscribe()
        legacySubscription = undefined
        if (response.status === 401) {
          if (version === revision) publish({ mode, session: null, status: 'signed-out' })
        } else {
          if (!response.ok) throw new Error('Authentication unavailable')
          const data = await response.json()
          if (typeof data.user?.id !== 'string') throw new Error('Invalid session response')
          if (version === revision) publish({ mode, session: { user: data.user }, status: 'signed-in' })
        }
      }
    } catch {
      if (version === revision) publish({ ...snapshot, status: 'unavailable' })
    }
    return snapshot
  })()
  pending = operation
  try {
    return await operation
  } finally {
    if (pending === operation) pending = undefined
  }
}

export function notifyAuthChange() {
  revision += 1
  pending = undefined
  channel?.postMessage('changed')
  void refreshAuth()
}

export function subscribeAuth(listener: () => void) {
  listeners.add(listener)
  if (!started && typeof window !== 'undefined') {
    started = true
    window.addEventListener('focus', () => { void refreshAuth() })
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible') void refreshAuth()
    })
    if ('BroadcastChannel' in window) {
      channel = new BroadcastChannel('tcw-auth-state')
      channel.onmessage = () => { revision += 1; pending = undefined; void refreshAuth() }
    }
    void refreshAuth()
  }
  return () => { listeners.delete(listener) }
}

export async function signOut() {
  const current = await refreshAuth()
  if (current.mode === 'supabase') {
    const { getSupabase } = await import('./supabase')
    const { error } = await getSupabase().auth.signOut()
    if (error) throw error
  } else if (current.mode === 'better-auth') {
    const response = await fetch('/api/auth/logout', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-TCW-Action': '1' },
      body: '{}',
    })
    if (!response.ok) throw new Error('ログアウトできませんでした。しばらくしてからお試しください。')
  } else {
    throw new Error('ログイン状態を確認できません。')
  }
  revision += 1
  publish({ ...snapshot, session: null, status: 'signed-out' })
  notifyAuthChange()
}
