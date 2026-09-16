import { createHmac } from 'node:crypto'
import { isIP } from 'node:net'
import { Pool } from 'pg'
import { createAppAuth } from './auth-config.ts'
import { AuthHttpError, createAuthFacade } from './auth-http.ts'
import { journalFromEnvironment } from '../../auth-tools/journal-config.mjs'

export const admissionScript = `
for i = 1, #KEYS do
  local current = tonumber(redis.call('GET', KEYS[i]) or '0')
  if current >= tonumber(ARGV[(i - 1) * 2 + 1]) then return 0 end
end
for i = 1, #KEYS do
  local value = redis.call('INCR', KEYS[i])
  if value == 1 then redis.call('EXPIRE', KEYS[i], ARGV[(i - 1) * 2 + 2]) end
end
return 1
`

function required(name: string) {
  const value = process.env[name]
  if (!value) throw new AuthHttpError(503)
  return value
}

export function trustedClientIp(request: Request) {
  if (process.env.VERCEL !== '1') return 'unresolved'
  const value = request.headers.get('x-forwarded-for')?.trim() ?? ''
  return isIP(value) ? value : 'unresolved'
}

function buildRuntime() {
  if (process.env.AUTH_MODE !== 'better-auth') throw new AuthHttpError(503)
  const origin = required('BETTER_AUTH_URL')
  const secret = required('BETTER_AUTH_SECRET')
  const audience = required('AUTH_JWT_AUDIENCE')
  const connection = new URL(required('AUTH_DATABASE_URL'))
  if (!['postgres:', 'postgresql:'].includes(connection.protocol)) throw new AuthHttpError(503)
  if (new URL(origin).protocol === 'https:') connection.searchParams.set('sslmode', 'verify-full')
  const database = new Pool({
    connectionString: connection.toString(),
    max: 3,
    idleTimeoutMillis: 10000,
    connectionTimeoutMillis: 5000,
    statement_timeout: 10000,
  })
  database.on('error', () => { console.error('Authentication database connection unavailable') })
  const digest = (value: string) => createHmac('sha256', secret).update(value).digest('hex')
  const admissionsPaused = () => process.env.AUTH_ADMISSIONS_PAUSED === 'true'

  async function admit(request: Request, action: 'send' | 'verify' | 'session', email?: string) {
    const now = Date.now()
    const ip = digest(`ip:${trustedClientIp(request)}`)
    const minute = Math.floor(now / 60000)
    const hour = Math.floor(now / 3600000)
    const day = Math.floor(now / 86400000)
    const namespace = `auth:v1:${digest(origin).slice(0, 16)}`
    let limits: [string, number, number][] = [
      [`${namespace}:${action}:ip:${ip}:${minute}`, action === 'verify' ? 30 : 120, 120],
      [`${namespace}:${action}:global:${minute}`, 2000, 120],
    ]
    if (action === 'send') {
      const configuredCap = Number(required('AUTH_MAIL_DAILY_LIMIT'))
      if (!Number.isInteger(configuredCap) || configuredCap < 1 || !email) throw new AuthHttpError(503)
      const mail = digest(`email:${email}`)
      limits = [
        [`${namespace}:mail:cooldown:${mail}`, 1, 60],
        [`${namespace}:mail:email:${mail}:${hour}`, 5, 7200],
        [`${namespace}:mail:ip:${ip}:${hour}`, 20, 7200],
        [`${namespace}:mail:global:${day}`, Math.min(200, configuredCap), 172800],
      ]
    }
    const endpoint = new URL(required('AUTH_REDIS_REST_URL'))
    if (endpoint.protocol !== 'https:') throw new AuthHttpError(503)
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { Authorization: `Bearer ${required('AUTH_REDIS_REST_TOKEN')}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(['EVAL', admissionScript, limits.length, ...limits.map(([key]) => key), ...limits.flatMap(([, limit, ttl]) => [limit, ttl])]),
      cache: 'no-store',
      signal: AbortSignal.timeout(5000),
    })
    if (!response.ok) throw new AuthHttpError(503)
    const data = await response.json()
    if (data.error || ![0, 1].includes(data.result)) throw new AuthHttpError(503)
    if (data.result === 0) throw new AuthHttpError(429)
  }

  const auth = createAppAuth({
    database,
    origin,
    secret,
    audience,
    sendMagicLink: async ({ email, token }) => {
      const link = new URL('/auth/callback', origin)
      link.hash = new URLSearchParams({ token }).toString()
      const response = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${required('RESEND_API_KEY')}`,
          'Content-Type': 'application/json',
          'Idempotency-Key': `login-${digest(token)}`,
        },
        body: JSON.stringify({
          from: required('AUTH_MAIL_FROM'),
          to: [email],
          subject: 'Tech Content のログインリンク',
          text: `以下のリンクを開き、「ログインする」を押してください。リンクの有効期限は15分です。\n\n${link.toString()}\n\n心当たりがない場合は、このメールを無視してください。`,
        }),
        signal: AbortSignal.timeout(10000),
        cache: 'no-store',
      })
      if (!response.ok) throw new AuthHttpError(503)
      const delivery = await response.json()
      if (typeof delivery.id !== 'string') throw new AuthHttpError(503)
    },
  })
  const identityJournal = {
    assertCurrent: () => journalFromEnvironment(database).assertCurrent(),
    mutate: <T>(kind: string, work: () => Promise<T>): Promise<T> => journalFromEnvironment(database).mutate(kind, work),
  }
  const facade = createAuthFacade({ auth, database, origin, admit, admissionsPaused, identityJournal })
  return { auth, facade, origin, admissionsPaused }
}

let runtime: ReturnType<typeof buildRuntime> | undefined

export function getAuthRuntime() {
  runtime ??= buildRuntime()
  return runtime
}
