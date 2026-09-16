import { createHash } from 'node:crypto'
import { Pool } from 'pg'
import { readInventory } from './encrypted-inventory.mjs'

export function normalizeInventory(inventory) {
  if (!inventory || inventory.version !== 1 || !Array.isArray(inventory.users) || !Number.isFinite(Date.parse(inventory.snapshotAt))) {
    throw new Error('Invalid inventory envelope')
  }
  const emails = new Set()
  const ids = new Set()
  const rejected = []
  const records = []
  for (const [index, user] of inventory.users.entries()) {
    let reason
    const email = typeof user.email === 'string' ? user.email.trim().toLowerCase() : ''
    if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(user.id ?? '')) reason = 'invalid_id'
    else if (!/^[\x21-\x7e]+@[^\s@]+\.[^\s@]+$/.test(email) || /[^\x21-\x7e]/.test(email) || email.length > 254 || (email.match(/@/g) ?? []).length !== 1) reason = 'email_requires_review'
    else if (typeof user.emailVerified !== 'boolean' || !['active', 'disabled', 'deleted'].includes(user.status) || !Number.isFinite(Date.parse(user.createdAt))) reason = 'invalid_status_or_date'
    else if (user.unsupportedIdentity) reason = 'unsupported_identity'
    else if (emails.has(email) || ids.has(user.id)) reason = 'normalization_collision'
    if (reason) {
      rejected.push({ row: index, reason })
      continue
    }
    emails.add(email)
    ids.add(user.id)
    records.push({ id: user.id, email, emailVerified: user.emailVerified, status: user.status, createdAt: new Date(user.createdAt).toISOString() })
  }
  return { records, rejected, snapshotAt: new Date(inventory.snapshotAt).toISOString() }
}

const fingerprint = (record) => createHash('sha256').update(JSON.stringify(record)).digest('hex')

export async function importInventory(pool, inventory, apply = false) {
  const { records, rejected, snapshotAt } = normalizeInventory(inventory)
  const report = { mode: apply ? 'apply' : 'dry-run', sourceRows: inventory.users.length, created: 0, updated: 0, unchanged: 0, rejected }
  if (rejected.length) return report
  const client = await pool.connect()
  try {
    await client.query('BEGIN')
    if (apply) {
      await client.query('SELECT pg_advisory_xact_lock(42042)')
      await client.query('LOCK TABLE "user" IN SHARE ROW EXCLUSIVE MODE')
    }
    for (const [index, record] of records.entries()) {
      const hash = fingerprint(record)
      const current = (await client.query('SELECT u.*, i.record_hash, i.snapshot_at FROM "user" u LEFT JOIN auth_import i ON i.user_id = u.id WHERE u.id = $1 OR u.email = $2', [record.id, record.email])).rows
      if (current.length && (current.length !== 1 || current[0].id !== record.id || !current[0].record_hash)) {
        report.rejected.push({ row: index, reason: 'target_identity_conflict' })
        continue
      }
      if (current.length) {
        const row = current[0]
        const previousSnapshot = row.snapshot_at.toISOString()
        if (previousSnapshot > snapshotAt || (previousSnapshot === snapshotAt && row.record_hash !== hash)) {
          report.rejected.push({ row: index, reason: 'stale_or_conflicting_snapshot' })
          continue
        }
        const actual = fingerprint({ id: row.id, email: row.email, emailVerified: row.emailVerified, status: row.accountStatus, createdAt: row.createdAt.toISOString() })
        if (actual !== row.record_hash || row.createdAt.toISOString() !== record.createdAt) {
          report.rejected.push({ row: index, reason: 'target_changed_since_import' })
          continue
        }
        if (row.record_hash === hash) {
          report.unchanged += 1
          if (apply && previousSnapshot < snapshotAt) {
            await client.query('UPDATE auth_import SET snapshot_at = $1 WHERE user_id = $2', [snapshotAt, record.id])
          }
          continue
        }
        report.updated += 1
      } else report.created += 1
      if (apply) {
        await client.query('INSERT INTO "user" (id, name, email, "emailVerified", "accountStatus", "createdAt", "updatedAt") VALUES ($1, $2, $3, $4, $5, $6, now()) ON CONFLICT (id) DO UPDATE SET email = EXCLUDED.email, "emailVerified" = EXCLUDED."emailVerified", "accountStatus" = EXCLUDED."accountStatus", "updatedAt" = now()', [record.id, '', record.email, record.emailVerified, record.status, record.createdAt])
        await client.query('INSERT INTO auth_import (source_id, user_id, record_hash, snapshot_at) VALUES ($1, $1, $2, $3) ON CONFLICT (source_id) DO UPDATE SET record_hash = EXCLUDED.record_hash, snapshot_at = EXCLUDED.snapshot_at, imported_at = now()', [record.id, hash, snapshotAt])
      }
    }
    await client.query(apply && !report.rejected.length ? 'COMMIT' : 'ROLLBACK')
    return { ...report, committed: apply && !report.rejected.length }
  } catch (error) {
    await client.query('ROLLBACK').catch(() => {})
    throw error
  } finally {
    client.release()
  }
}

async function main() {
  const path = process.argv.find((argument) => argument.startsWith('--input='))?.slice(8)
  if (!path || !process.env.AUTH_DATABASE_URL || !process.env.AUTH_IMPORT_KEY) throw new Error('Import inputs are required')
  const inventory = await readInventory(path, process.env.AUTH_IMPORT_KEY)
  const connection = new URL(process.env.AUTH_DATABASE_URL)
  if (!['postgres:', 'postgresql:'].includes(connection.protocol)) throw new Error('Invalid target connection')
  if (connection.hostname !== 'tcw-auth042-postgres') connection.searchParams.set('sslmode', 'verify-full')
  const pool = new Pool({ connectionString: connection.toString(), max: 3, connectionTimeoutMillis: 5000, statement_timeout: 30000 })
  try {
    const apply = process.argv.includes('--apply')
    if (apply && (process.env.AUTH_IMPORT_PHASE !== 'precutover' || process.env.AUTH_ADMISSIONS_PAUSED !== 'true')) throw new Error('Apply requires the paused precutover phase')
    const { journalFromEnvironment } = await import('./journal-config.mjs')
    const report = apply ? await journalFromEnvironment(pool).mutate('source-import', () => importInventory(pool, inventory, true)) : await importInventory(pool, inventory, false)
    console.log(JSON.stringify(report))
    if (report.rejected.length) process.exitCode = 1
  } finally {
    await pool.end()
  }
}

if (process.argv[1] && new URL(import.meta.url).pathname === process.argv[1]) {
  main().catch(() => { console.error('Identity import failed; review the encrypted inventory and database configuration.'); process.exitCode = 1 })
}
