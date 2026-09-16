import { randomUUID } from 'node:crypto'
import { betterAuth } from 'better-auth'
import { APIError } from 'better-auth/api'
import { jwt, magicLink } from 'better-auth/plugins'
import type { Pool } from 'pg'

export type LoginDelivery = { email: string; token: string }

export type AuthConfiguration = {
  database: Pool
  origin: string
  secret: string
  audience: string
  sendMagicLink: (delivery: LoginDelivery) => Promise<void>
}

export function createAppAuth(configuration: AuthConfiguration) {
  const { database, origin, secret, audience, sendMagicLink } = configuration
  const canonical = new URL(origin)
  if (canonical.origin !== origin || secret.length < 32 || !audience) {
    throw new Error('Invalid authentication configuration')
  }
  if (canonical.protocol !== 'https:' && canonical.hostname !== 'localhost') {
    throw new Error('Authentication requires HTTPS')
  }

  return betterAuth({
    appName: 'Tech Content',
    baseURL: origin,
    basePath: '/api/auth',
    secret,
    database,
    trustedOrigins: [origin],
    emailAndPassword: { enabled: false },
    telemetry: { enabled: false },
    logger: { disabled: true },
    advanced: {
      useSecureCookies: canonical.protocol === 'https:',
      database: { generateId: () => randomUUID() },
      defaultCookieAttributes: { httpOnly: true, sameSite: 'lax', path: '/' },
    },
    user: {
      additionalFields: {
        accountStatus: {
          type: 'string',
          required: true,
          defaultValue: 'active',
          input: false,
          returned: false,
        },
      },
    },
    session: {
      expiresIn: 7 * 24 * 60 * 60,
      disableSessionRefresh: true,
      cookieCache: { enabled: false },
    },
    databaseHooks: {
      session: {
        create: {
          before: async (session) => {
            const result = await database.query(
              'SELECT "accountStatus", "emailVerified" FROM "user" WHERE id = $1',
              [session.userId],
            )
            const user = result.rows[0]
            if (!user || user.accountStatus !== 'active' || !user.emailVerified) {
              throw new APIError('FORBIDDEN', { message: 'Sign-in unavailable' })
            }
          },
        },
      },
    },
    plugins: [
      magicLink({
        expiresIn: 15 * 60,
        storeToken: 'hashed',
        sendMagicLink: async ({ email, token }) => sendMagicLink({ email, token }),
      }),
      jwt({
        disableSettingJwtHeader: true,
        jwks: { keyPairConfig: { alg: 'ES256' } },
        jwt: {
          issuer: origin,
          audience,
          expirationTime: '60s',
          definePayload: () => ({}),
          getSubject: ({ user }) => user.id,
        },
      }),
    ],
  })
}

export type AppAuth = ReturnType<typeof createAppAuth>
