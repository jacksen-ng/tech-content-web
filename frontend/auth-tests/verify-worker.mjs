import { Pool } from 'pg'
import { createAppAuth } from '../lib/server/auth-config.ts'

let input = ''
for await (const chunk of process.stdin) input += chunk
const { connection, origin, audience, secret, token } = JSON.parse(input)
if (new URL(connection).hostname !== 'tcw-auth042-postgres') throw new Error('Isolated PostgreSQL required')
const database = new Pool({ connectionString: connection, max: 1 })
try {
  const auth = createAppAuth({ database, origin, audience, secret, sendMagicLink: async () => {} })
  const response = await auth.api.magicLinkVerify({ query: { token }, headers: new Headers({ origin }), asResponse: true })
  process.stdout.write(String(response.status))
} finally {
  await database.end()
}
