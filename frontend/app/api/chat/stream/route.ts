import { bridgeChat } from '@/lib/server/auth-chat'
import { authFailure } from '@/lib/server/auth-http'
import { getAuthRuntime } from '@/lib/server/auth-runtime'

export const runtime = 'nodejs'
export const maxDuration = 300

export async function POST(request: Request) {
  try {
    return await bridgeChat(
      request,
      getAuthRuntime(),
      process.env.AUTH_BACKEND_URL ?? '',
      process.env.AUTH_BRIDGE_SECRET ?? '',
    )
  } catch (error) {
    return authFailure(error)
  }
}
