import { authFailure, authJson } from '@/lib/server/auth-http'
import { getAuthRuntime } from '@/lib/server/auth-runtime'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function GET(request: Request) {
  const mode = process.env.AUTH_MODE === 'better-auth' ? 'better-auth' : 'supabase'
  let response: Response
  try {
    response = mode === 'supabase'
      ? authJson({ mode })
      : await getAuthRuntime().facade.handle(request, 'session')
  } catch (error) {
    response = authFailure(error)
  }
  response.headers.set('X-TCW-Auth-Mode', mode)
  return response
}
