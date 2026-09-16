import { Pool } from 'pg'
import { readInventory, writeInventory } from './encrypted-inventory.mjs'
import { normalizeInventory } from './identity-import.mjs'

export async function exportSource(pool, previous) {
  const client = await pool.connect()
  try {
    await client.query('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY')
    const snapshotAt = (await client.query('SELECT transaction_timestamp() AS now')).rows[0].now.toISOString()
    const rows = (await client.query(`SELECT u.id, u.email, u.email_confirmed_at, u.banned_until, u.deleted_at, u.created_at,
      u.is_anonymous, u.is_sso_user,
      ARRAY(SELECT i.provider FROM auth.identities i WHERE i.user_id = u.id) AS providers
      FROM auth.users u ORDER BY u.id`)).rows
    const users = rows.map((row) => ({
      id: row.id,
      email: row.email,
      emailVerified: !!row.email_confirmed_at,
      status: row.deleted_at ? 'deleted' : row.banned_until && row.banned_until.getTime() > Date.parse(snapshotAt) ? 'disabled' : 'active',
      createdAt: row.created_at.toISOString(),
      unsupportedIdentity: !!row.is_anonymous || !!row.is_sso_user || row.providers.some((provider) => provider !== 'email'),
    }))
    if (previous) {
      const normalized = normalizeInventory(previous)
      if (normalized.rejected.length || normalized.snapshotAt >= snapshotAt) throw new Error('Previous inventory requires review')
      const seen = new Set(users.map((user) => user.id))
      for (const user of normalized.records) {
        if (!seen.has(user.id)) users.push({ ...user, status: 'deleted' })
      }
    }
    await client.query('COMMIT')
    return { version: 1, snapshotAt, users }
  } catch (error) {
    await client.query('ROLLBACK').catch(() => {})
    throw error
  } finally {
    client.release()
  }
}

async function main() {
  const path = process.argv.find((arg) => arg.startsWith('--output='))?.slice(9)
  const previousPath = process.argv.find((arg) => arg.startsWith('--previous='))?.slice(11)
  if (!path || !process.env.AUTH_SOURCE_DATABASE_URL || !process.env.AUTH_IMPORT_KEY) throw new Error('Export inputs are required')
  const connection = new URL(process.env.AUTH_SOURCE_DATABASE_URL)
  if (!['postgres:', 'postgresql:'].includes(connection.protocol)) throw new Error('Invalid source connection')
  if (connection.hostname !== 'tcw-auth042-postgres') connection.searchParams.set('sslmode', 'verify-full')
  const pool = new Pool({ connectionString: connection.toString(), max: 1, connectionTimeoutMillis: 5000, statement_timeout: 30000 })
  try {
    const previous = previousPath ? await readInventory(previousPath, process.env.AUTH_IMPORT_KEY) : undefined
    const inventory = await exportSource(pool, previous)
    await writeInventory(path, inventory, process.env.AUTH_IMPORT_KEY)
    const { rejected } = normalizeInventory(inventory)
    console.log(JSON.stringify({ sourceRows: inventory.users.length, rejected }))
    if (rejected.length) process.exitCode = 1
  } finally {
    await pool.end()
  }
}

if (process.argv[1] && new URL(import.meta.url).pathname === process.argv[1]) {
  main().catch(() => { console.error('Source export failed; review access, schema and output location.'); process.exitCode = 1 })
}
