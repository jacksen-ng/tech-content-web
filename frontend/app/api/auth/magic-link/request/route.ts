import { authFailure } from '@/lib/server/auth-http'
import { getAuthRuntime } from '@/lib/server/auth-runtime'

export const runtime = 'nodejs'

export async function POST(request: Request) {
  try {
    return await getAuthRuntime().facade.handle(request, 'request')
  } catch (error) {
    return authFailure(error)
  }
}
