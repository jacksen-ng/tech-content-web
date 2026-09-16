import type { Pool } from 'pg'
import type { AppAuth } from './auth-config'

export class AuthHttpError extends Error {
  status: number

  constructor(status: number) {
    super('Authentication request failed')
    this.status = status
  }
}

const messages: Record<number, string> = {
  400: '入力内容またはログインリンクをご確認ください。',
  401: 'ログインが必要です。編集中の内容を保存してから、再度ログインしてください。',
  403: 'このリクエストは許可されていません。',
  404: 'この会話は利用できません。新しい会話を開始してください。',
  405: 'この操作は利用できません。',
  409: 'アカウントが変更されました。編集中の内容を保存してから、ページを再読み込みしてください。',
  413: '送信内容が大きすぎます。',
  429: 'しばらく待ってから、もう一度お試しください。',
  503: '一時的に利用できません。編集中の内容を保存して、しばらくしてからお試しください。',
}

export function authJson(body: unknown, status = 200, source?: Headers) {
  const headers = new Headers({
    'Cache-Control': 'no-store',
    'Content-Type': 'application/json; charset=utf-8',
    'Referrer-Policy': 'no-referrer',
    'X-Content-Type-Options': 'nosniff',
  })
  for (const cookie of source?.getSetCookie() ?? []) headers.append('Set-Cookie', cookie)
  if (status === 429) headers.set('Retry-After', '60')
  return new Response(JSON.stringify(body), { status, headers })
}

export function authFailure(error: unknown) {
  const status = error instanceof AuthHttpError ? error.status : 503
  return authJson({ detail: messages[status] ?? messages[503] }, status)
}

export function requireBrowserPost(request: Request, origin: string) {
  if (request.method !== 'POST') throw new AuthHttpError(405)
  if (request.headers.get('origin') !== origin || request.headers.get('x-tcw-action') !== '1') {
    throw new AuthHttpError(403)
  }
  if (request.headers.get('content-type')?.split(';')[0].trim() !== 'application/json') {
    throw new AuthHttpError(400)
  }
}

export async function readJson(request: Request, limit = 4096): Promise<Record<string, unknown>> {
  const reader = request.body?.getReader()
  if (!reader) throw new AuthHttpError(400)
  const chunks: Uint8Array[] = []
  let size = 0
  try {
    for (;;) {
      const { value, done } = await reader.read()
      if (done) break
      size += value.length
      if (size > limit) {
        await reader.cancel()
        throw new AuthHttpError(413)
      }
      chunks.push(value)
    }
    const body: unknown = JSON.parse(Buffer.concat(chunks).toString('utf8'))
    if (!body || typeof body !== 'object' || Array.isArray(body)) throw new AuthHttpError(400)
    return body as Record<string, unknown>
  } catch (error) {
    if (error instanceof AuthHttpError) throw error
    throw new AuthHttpError(400)
  } finally {
    reader.releaseLock()
  }
}

export function sessionHeaders(request: Request, origin: string) {
  return new Headers({
    origin,
    cookie: request.headers.get('cookie') ?? '',
    'content-type': 'application/json',
  })
}

type Dependencies = {
  auth: AppAuth
  database: Pool
  origin: string
  admissionsPaused: () => boolean
  admit: (request: Request, action: 'send' | 'verify' | 'session', email?: string) => Promise<void>
  identityJournal?: {
    assertCurrent: () => Promise<unknown>
    mutate: <T>(kind: string, work: () => Promise<T>) => Promise<T>
  }
}

export function createAuthFacade(dependencies: Dependencies) {
  const { auth, database, origin, admit, admissionsPaused } = dependencies

  async function activeSession(request: Request) {
    const session = await auth.api.getSession({
      headers: sessionHeaders(request, origin),
      query: { disableCookieCache: true },
    })
    if (!session) throw new AuthHttpError(401)
    await dependencies.identityJournal?.assertCurrent()
    const result = await database.query(
      'SELECT "accountStatus", "emailVerified" FROM "user" WHERE id = $1',
      [session.user.id],
    )
    const user = result.rows[0]
    if (!user || user.accountStatus !== 'active' || !user.emailVerified) throw new AuthHttpError(401)
    return session
  }

  async function handle(request: Request, action: 'request' | 'verify' | 'session' | 'logout' | 'jwks') {
    try {
      if (action === 'jwks') {
        if (request.method !== 'GET') throw new AuthHttpError(405)
        const result = await auth.api.getJwks()
        return Response.json(result, { headers: { 'Cache-Control': 'public, max-age=60' } })
      }
      if (action === 'session') {
        if (request.method !== 'GET') throw new AuthHttpError(405)
        await admit(request, 'session')
        const session = await activeSession(request)
        return authJson({ user: { id: session.user.id, email: session.user.email }, expiresAt: session.session.expiresAt })
      }
      requireBrowserPost(request, origin)
      const body = await readJson(request)
      if (action === 'logout') {
        const logout = async () => {
          const current = await auth.api.getSession({
            headers: sessionHeaders(request, origin),
            query: { disableCookieCache: true },
          })
          const response = await auth.api.signOut({ headers: sessionHeaders(request, origin), asResponse: true })
          if (!response.ok) throw new AuthHttpError(503)
          if (current) {
            const remaining = await database.query('SELECT id FROM session WHERE id = $1', [current.session.id])
            if (remaining.rows.length) throw new AuthHttpError(503)
          }
          return response
        }
        const response = dependencies.identityJournal ? await dependencies.identityJournal.mutate('logout', logout) : await logout()
        return authJson({ success: true }, 200, response.headers)
      }
      if (admissionsPaused()) throw new AuthHttpError(503)
      if (action === 'request') {
        if (typeof body.email !== 'string') throw new AuthHttpError(400)
        const email = body.email.trim().toLowerCase()
        if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new AuthHttpError(400)
        await admit(request, 'send', email)
        const response = await auth.api.signInMagicLink({
          headers: sessionHeaders(request, origin),
          body: { email },
          asResponse: true,
        })
        if (!response.ok) throw new AuthHttpError(response.status < 500 ? 400 : 503)
        return authJson({ accepted: true })
      }
      if (typeof body.token !== 'string' || !/^[a-zA-Z]{32}$/.test(body.token)) throw new AuthHttpError(400)
      const token = body.token
      await admit(request, 'verify')
      const verify = (): Promise<Response> => auth.api.magicLinkVerify({
        headers: sessionHeaders(request, origin),
        query: { token },
        asResponse: true,
      })
      const response = dependencies.identityJournal ? await dependencies.identityJournal.mutate('verify', verify) : await verify()
      if (response.status !== 200) throw new AuthHttpError(response.status >= 500 ? 503 : 400)
      return authJson({ success: true, destination: '/workspace' }, 200, response.headers)
    } catch (error) {
      return authFailure(error)
    }
  }

  return { handle, activeSession }
}
