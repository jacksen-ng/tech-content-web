import { getSupabase, isSupabaseConfigured } from './supabase'
import { refreshAuth } from './auth-session'
import type { ChatRequest, PostSummary, PublisherSummary } from './types'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

/**
 * Bearer header for the one metered endpoint.
 *
 * getSession refreshes an expired access token before returning it, so a
 * long editing session does not start failing with 401 mid-way. The
 * library endpoints stay public and deliberately do not call this.
 */
async function authHeaders(ownerId: string): Promise<Record<string, string>> {
  if (!isSupabaseConfigured()) return {}
  const { data } = await getSupabase().auth.getSession()
  if (data.session?.user.id !== ownerId) throw new Error('アカウントが変更されました。内容を保存してから再度ログインしてください。')
  const token = data.session?.access_token
  return token ? { Authorization: `Bearer ${token}` } : {}
}

export async function chat(req: ChatRequest, options: { signal?: AbortSignal; ownerId?: string } = {}): Promise<Response> {
  const current = await refreshAuth()
  if (current.status !== 'signed-in' || !options.ownerId || current.session?.user.id !== options.ownerId) {
    throw new Error('ログイン状態が変更されました。編集中の内容を保存してから、再度ログインしてください。')
  }
  const betterAuth = current.mode === 'better-auth'
  const res = await fetch(betterAuth ? '/api/chat/stream' : `${API_BASE}/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
      ...(betterAuth ? { 'X-TCW-Action': '1', 'X-TCW-Session-User': options.ownerId } : await authHeaders(options.ownerId)),
    },
    body: JSON.stringify(req),
    signal: options.signal,
  })

  if (!res.ok) {
    if ([401, 409, 503].includes(res.status)) void refreshAuth()
    const errorData = await res.json().catch(() => ({}))
    throw new Error(errorData.detail || 'APIリクエストに失敗しました')
  }

  return res
}

export async function getLibrarySources(): Promise<PublisherSummary[]> {
  const res = await fetch(`${API_BASE}/library/sources`)
  if (!res.ok) throw new Error(`failed to load publishers: ${res.status}`)
  const data = (await res.json()) as { publishers: PublisherSummary[] }
  return data.publishers
}

export async function getLibraryPosts(
  publisher: string,
  opts: { limit?: number; offset?: number } = {},
): Promise<{ total: number; posts: PostSummary[] }> {
  const params = new URLSearchParams()
  if (opts.limit != null) params.set('limit', String(opts.limit))
  if (opts.offset != null) params.set('offset', String(opts.offset))
  const qs = params.toString()
  const url = `${API_BASE}/library/sources/${publisher}/posts${qs ? `?${qs}` : ''}`
  const res = await fetch(url)
  if (!res.ok) throw new Error(`failed to load posts for ${publisher}: ${res.status}`)
  const data = (await res.json()) as { total: number; posts: PostSummary[] }
  return { total: data.total, posts: data.posts }
}
