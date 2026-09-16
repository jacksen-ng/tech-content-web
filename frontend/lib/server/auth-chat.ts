import type { AppAuth } from './auth-config'
import { AuthHttpError, authFailure, authJson, readJson, requireBrowserPost, sessionHeaders } from './auth-http.ts'
import type { createAuthFacade } from './auth-http'

type BridgeRuntime = {
  auth: AppAuth
  facade: ReturnType<typeof createAuthFacade>
  origin: string
  admissionsPaused: () => boolean
}

export async function bridgeChat(
  request: Request,
  runtime: BridgeRuntime,
  backend: string,
  bridgeSecret: string,
  fetchUpstream: typeof fetch = fetch,
) {
  try {
    requireBrowserPost(request, runtime.origin)
    if (runtime.admissionsPaused()) throw new AuthHttpError(503)
    const target = new URL(backend)
    if (target.origin !== backend || bridgeSecret.length < 32) throw new AuthHttpError(503)
    if (target.protocol !== 'https:' && !(target.protocol === 'http:' && ['localhost', 'backend'].includes(target.hostname))) {
      throw new AuthHttpError(503)
    }
    const current = await runtime.facade.activeSession(request)
    if (request.headers.get('x-tcw-session-user') !== current.user.id) throw new AuthHttpError(409)
    const body = await readJson(request, 512 * 1024)
    const { token } = await runtime.auth.api.getToken({ headers: sessionHeaders(request, runtime.origin) })
    const upstream = await fetchUpstream(new URL('/chat/stream', target), {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'X-Auth-Bridge': bridgeSecret,
        'Content-Type': 'application/json',
        Accept: 'text/event-stream',
      },
      body: JSON.stringify(body),
      cache: 'no-store',
      redirect: 'error',
      signal: AbortSignal.any([request.signal, AbortSignal.timeout(300000)]),
    })
    if (!upstream.ok) {
      await upstream.body?.cancel()
      if (upstream.status === 429) {
        const response = authJson({ detail: '本日の利用上限に達しました。明日またお試しください。' }, 429)
        response.headers.delete('Retry-After')
        return response
      }
      if ([401, 403, 404].includes(upstream.status)) {
        throw new AuthHttpError(upstream.status)
      }
      throw new AuthHttpError(503)
    }
    if (!upstream.headers.get('content-type')?.startsWith('text/event-stream') || !upstream.body) {
      await upstream.body?.cancel()
      throw new AuthHttpError(503)
    }
    return new Response(upstream.body, {
      headers: {
        'Content-Type': 'text/event-stream; charset=utf-8',
        'Cache-Control': 'no-store',
        'X-Accel-Buffering': 'no',
      },
    })
  } catch (error) {
    return authFailure(error)
  }
}
