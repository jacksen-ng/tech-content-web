import { createHash } from 'node:crypto'
import { readdir, readFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { Pool } from 'pg'

const connection = process.env.AUTH_DATABASE_URL
if (!connection) throw new Error('AUTH_DATABASE_URL is required')
const target = new URL(connection)
if (!['postgres:', 'postgresql:'].includes(target.protocol)) throw new Error('Invalid target connection')
if (target.hostname !== 'tcw-auth042-postgres') target.searchParams.set('sslmode', 'verify-full')
const apply = process.argv.includes('--apply')
const pool = new Pool({ connectionString: target.toString(), max: 1, connectionTimeoutMillis: 5000, statement_timeout: 30000 })
const directory = fileURLToPath(new URL('../auth/migrations/', import.meta.url))
const client = await pool.connect()
try {
  await client.query('BEGIN')
  if (apply) await client.query('SELECT pg_advisory_xact_lock(42042)')
  const ledgerExists = (await client.query("SELECT to_regclass('auth_schema_migrations') AS name")).rows[0].name
  const applied = ledgerExists ? (await client.query('SELECT version, checksum FROM auth_schema_migrations')).rows : []
  const pending = []
  for (const name of (await readdir(directory)).filter((name) => /^\d{3}[-\w]+\.sql$/.test(name)).sort()) {
    const sql = await readFile(`${directory}/${name}`, 'utf8')
    const checksum = createHash('sha256').update(sql).digest('hex')
    const previous = applied.find((entry) => entry.version === name)
    if (previous && previous.checksum !== checksum) throw new Error('Applied migration checksum differs')
    if (!previous) pending.push({ name, checksum, sql })
  }
  if (apply && pending.length) {
    if (!ledgerExists) {
      const existing = await client.query("SELECT to_regclass('public.user') AS name")
      if (existing.rows[0].name) throw new Error('Refusing to adopt unversioned existing auth tables')
      await client.query('CREATE TABLE auth_schema_migrations (version text PRIMARY KEY, checksum text NOT NULL, applied_at timestamptz NOT NULL DEFAULT now())')
    }
    for (const item of pending) {
      await client.query(item.sql)
      await client.query('INSERT INTO auth_schema_migrations (version, checksum) VALUES ($1, $2)', [item.name, item.checksum])
    }
  }
  await client.query(apply ? 'COMMIT' : 'ROLLBACK')
  console.log(JSON.stringify({ mode: apply ? 'apply' : 'dry-run', previouslyApplied: applied.length, pending: pending.map((item) => item.name) }))
} catch {
  await client.query('ROLLBACK').catch(() => {})
  console.error('Schema migration failed; no migration transaction was committed.')
  process.exitCode = 1
} finally {
  client.release()
  await pool.end()
}
