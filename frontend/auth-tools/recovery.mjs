import { normalizeInventory } from './identity-import.mjs'

function validateOrigin(origin) {
  const parsed = new URL(origin)
  if (parsed.origin !== origin || (parsed.protocol !== 'https:' && !(parsed.protocol === 'http:' && parsed.hostname === 'localhost'))) throw new Error('A canonical recovery origin is required')
}

export async function captureRecoveryState(pool, origin) {
  validateOrigin(origin)
  const client = await pool.connect()
  try {
    await client.query('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY')
    const state = await captureRecoveryStateFromClient(client, origin)
    await client.query('COMMIT')
    return state
  } catch (error) {
    await client.query('ROLLBACK').catch(() => {})
    throw error
  } finally {
    client.release()
  }
}

export async function captureRecoveryStateFromClient(client, origin) {
  validateOrigin(origin)
  const snapshotAt = (await client.query('SELECT clock_timestamp() AS now')).rows[0].now.toISOString()
  const rows = (await client.query('SELECT u.id, u.email, u."emailVerified", u."accountStatus", u."createdAt", i.source_id, i.record_hash, i.snapshot_at FROM "user" u LEFT JOIN auth_import i ON i.user_id = u.id ORDER BY u.id')).rows
  const users = rows.map((row) => ({
    id: row.id, email: row.email, emailVerified: row.emailVerified,
    status: row.accountStatus, createdAt: row.createdAt.toISOString(),
    sourceImport: row.source_id ? { sourceId: row.source_id, recordHash: row.record_hash, snapshotAt: row.snapshot_at.toISOString() } : null,
  }))
  return { version: 1, kind: 'auth-recovery-state', origin, complete: true, snapshotAt, users }
}

export async function reconcileRestore(pool, state, options) {
  validateOrigin(options?.origin)
  const cutoff = Date.parse(options?.minimumSnapshotAt)
  if (!Number.isFinite(cutoff) || cutoff > Date.now()) throw new Error('An independently established recovery cutoff is required')
  if (!state || state.kind !== 'auth-recovery-state' || state.complete !== true) throw new Error('Complete independent recovery state is required')
  if (state.origin !== options.origin) throw new Error('Recovery state belongs to another application origin')
  const inventory = normalizeInventory(state)
  const snapshotTime = Date.parse(inventory.snapshotAt)
  if (inventory.rejected.length || snapshotTime < cutoff || snapshotTime > Date.now() + 5000) throw new Error('Recovery state is invalid or stale')
  const imports = new Map()
  for (const user of state.users) {
    const source = user.sourceImport
    if (source === null) continue
    if (!source || source.sourceId !== user.id || !/^[a-f0-9]{64}$/.test(source.recordHash) || !Number.isFinite(Date.parse(source.snapshotAt)) || Date.parse(source.snapshotAt) > snapshotTime) {
      throw new Error('Invalid recovery identity mapping')
    }
    imports.set(user.id, source)
  }
  const apply = options?.apply === true
  if (apply && (options.phase !== 'isolated-restore' || options.admissionsPaused !== true)) throw new Error('Restore apply requires isolated maintenance')
  const client = await pool.connect()
  try {
    await client.query('BEGIN')
    await client.query('SELECT pg_advisory_xact_lock(42042)')
    await client.query('LOCK TABLE "user", session, verification, auth_import IN SHARE ROW EXCLUSIVE MODE')
    const mappings = (await client.query('SELECT source_id, user_id FROM auth_import')).rows
    if (mappings.some((mapping) => mapping.source_id !== mapping.user_id)) throw new Error('Restored identity mapping is inconsistent')
    const existing = (await client.query('SELECT u.id, u.email, u."createdAt", u."updatedAt", u."accountStatus", u."emailVerified", i.source_id, i.record_hash, i.snapshot_at FROM "user" u LEFT JOIN auth_import i ON i.user_id = u.id')).rows
    const ids = new Set(inventory.records.map((user) => user.id))
    const absent = existing.filter((user) => !ids.has(user.id))
    const report = { mode: apply ? 'apply' : 'dry-run', created: 0, reconciled: 0, suppressedAbsent: absent.length, expiredSessions: 0, expiredLinks: 0, committed: false }
    for (const user of inventory.records) {
      const conflicts = existing.filter((row) => row.id === user.id || row.email === user.email)
      if (conflicts.length && (conflicts.length !== 1 || conflicts[0].id !== user.id || conflicts[0].createdAt.toISOString() !== user.createdAt)) {
        throw new Error('Restored identity conflicts with independent state')
      }
      const mapping = imports.get(user.id)
      if (conflicts[0]?.source_id && conflicts[0].source_id !== mapping?.sourceId) throw new Error('Restored import mapping conflicts with independent state')
      const current = conflicts[0]
      if (current?.source_id && mapping) {
        const restoredTimestamp = current.snapshot_at.getTime()
        const journalTimestamp = Date.parse(mapping.snapshotAt)
        if (restoredTimestamp > journalTimestamp || (restoredTimestamp === journalTimestamp && current.record_hash !== mapping.recordHash)) throw new Error('Recovery would rewind source identity state')
      }
      if (current && current.updatedAt.getTime() > snapshotTime && (current.email !== user.email || current.accountStatus !== user.status || current.emailVerified !== user.emailVerified)) throw new Error('Recovery would replace newer identity changes')
      if (conflicts.length) report.reconciled += 1
      else report.created += 1
      if (!apply) continue
      await client.query('INSERT INTO "user" (id, name, email, "emailVerified", "accountStatus", "createdAt", "updatedAt") VALUES ($1, $2, $3, $4, $5, $6, now()) ON CONFLICT (id) DO UPDATE SET email = EXCLUDED.email, "emailVerified" = EXCLUDED."emailVerified", "accountStatus" = EXCLUDED."accountStatus", "updatedAt" = now()', [user.id, '', user.email, user.emailVerified, user.status, user.createdAt])
      if (mapping) {
        await client.query('INSERT INTO auth_import (source_id, user_id, record_hash, snapshot_at) VALUES ($1, $1, $2, $3) ON CONFLICT (source_id) DO UPDATE SET record_hash = EXCLUDED.record_hash, snapshot_at = EXCLUDED.snapshot_at', [user.id, mapping.recordHash, mapping.snapshotAt])
      }
    }
    if (apply) {
      if (absent.length) await client.query('UPDATE "user" SET "accountStatus" = $1, "updatedAt" = now() WHERE id = ANY($2::text[])', ['deleted', absent.map((user) => user.id)])
      report.expiredSessions = (await client.query('UPDATE session SET "expiresAt" = LEAST("expiresAt", now() - interval \'1 second\'), "updatedAt" = now()')).rowCount
      report.expiredLinks = (await client.query('UPDATE verification SET "expiresAt" = LEAST("expiresAt", now() - interval \'1 second\'), "updatedAt" = now()')).rowCount
    } else {
      report.expiredSessions = (await client.query('SELECT count(*)::int AS n FROM session')).rows[0].n
      report.expiredLinks = (await client.query('SELECT count(*)::int AS n FROM verification')).rows[0].n
    }
    await client.query(apply ? 'COMMIT' : 'ROLLBACK')
    return { ...report, committed: apply }
  } catch (error) {
    await client.query('ROLLBACK').catch(() => {})
    throw error
  } finally {
    client.release()
  }
}
