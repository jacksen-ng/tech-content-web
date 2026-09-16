import { randomUUID } from 'node:crypto'
import { getAuthRuntime } from '../lib/server/auth-runtime.ts'
import { redisCommand } from './redis-fixture.mjs'

if (new URL(process.env.AUTH_DATABASE_URL).hostname !== 'tcw-auth042-postgres' || process.env.RESEND_API_KEY !== 'fixture-resend') throw new Error('Isolated runtime required')
let input = ''
for await (const chunk of process.stdin) input += chunk
const { email, ip } = JSON.parse(input)
if (!email.endsWith('@example.com')) throw new Error('Fixture recipient required')
let deliveries = 0
globalThis.fetch = async (target, init) => {
  const url = new URL(target)
  if (url.hostname === 'runtime-redis.invalid') return Response.json({ result: await redisCommand(...JSON.parse(init.body)) })
  if (url.toString() !== 'https://api.resend.com/emails') throw new Error('Unexpected fixture destination')
  deliveries += 1
  return Response.json({ id: randomUUID() })
}
const runtime = getAuthRuntime()
try {
  const origin = process.env.BETTER_AUTH_URL
  const response = await runtime.facade.handle(new Request(`${origin}/api/auth/magic-link/request`, {
    method: 'POST', headers: { origin, 'content-type': 'application/json', 'x-tcw-action': '1', 'x-forwarded-for': ip }, body: JSON.stringify({ email }),
  }), 'request')
  process.stdout.write(JSON.stringify({ status: response.status, deliveries }))
} finally {
  await runtime.auth.options.database.end()
}
