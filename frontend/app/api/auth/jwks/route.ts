import { authFailure } from '@/lib/server/auth-http'
import { getAuthRuntime } from '@/lib/server/auth-runtime'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

export async function GET(request: Request) {
  try {
    return await getAuthRuntime().facade.handle(request, 'jwks')
  } catch (error) {
    return authFailure(error)
  }
}
