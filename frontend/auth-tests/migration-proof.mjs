import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import test from 'node:test'
import { Pool } from 'pg'
import { importInventory, normalizeInventory } from '../auth-tools/identity-import.mjs'

const connection = process.env.AUTH_TEST_DATABASE_URL
if (!connection || new URL(connection).hostname !== 'tcw-auth042-postgres') throw new Error('Isolated PostgreSQL is required')

test('versioned migration and identity continuity proof', async (suite) => {
  const admin = new Pool({ connectionString: connection, max: 1 })
  const databaseName = `import_${randomUUID().replaceAll('-', '')}`
  await admin.query(`CREATE DATABASE "${databaseName}"`)
  const url = new URL(connection)
  url.pathname = `/${databaseName}`
  const pool = new Pool({ connectionString: url.toString(), max: 1 })
  const migrate = (...args) => JSON.parse(execFileSync(process.execPath, ['auth-tools/migrate.mjs', ...args], { env: { ...process.env, AUTH_DATABASE_URL: url.toString() } }).toString())
  const createdAt = '2026-08-01T00:00:00.000Z'
  const inventory = {
    version: 1,
    snapshotAt: '2026-09-16T00:00:00.000Z',
    users: [
      { id: randomUUID(), email: 'Verified@example.com', emailVerified: true, status: 'active', createdAt },
      { id: randomUUID(), email: 'pending@example.com', emailVerified: false, status: 'active', createdAt },
      { id: randomUUID(), email: 'banned@example.com', emailVerified: true, status: 'disabled', createdAt },
      { id: randomUUID(), email: 'deleted@example.com', emailVerified: true, status: 'deleted', createdAt },
    ],
  }
  try {
    await suite.test('schema dry-run writes nothing; versioned apply is repeatable', async () => {
      assert.equal(migrate().pending.length, 3)
      assert.equal((await pool.query("SELECT to_regclass('auth_schema_migrations') AS name")).rows[0].name, null)
      assert.equal(migrate('--apply').pending.length, 3)
      assert.equal(migrate('--apply').pending.length, 0)
    })
    await suite.test('import dry-run leaves the identity directory empty', async () => {
      const result = await importInventory(pool, inventory)
      assert.equal(result.created, 4)
      assert.equal(result.committed, false)
      assert.equal((await pool.query('SELECT count(*)::int AS n FROM "user"')).rows[0].n, 0)
    })
    await suite.test('apply preserves UUID, verification and suppression status', async () => {
      const result = await importInventory(pool, inventory, true)
      assert.equal(result.committed, true)
      const rows = (await pool.query('SELECT id, email, "emailVerified", "accountStatus" FROM "user"')).rows
      for (const input of inventory.users) {
        const row = rows.find((entry) => entry.id === input.id)
        assert.equal(row.email, input.email.toLowerCase())
        assert.equal(row.emailVerified, input.emailVerified)
        assert.equal(row.accountStatus, input.status)
      }
      const repeated = await importInventory(pool, inventory, true)
      assert.equal(repeated.unchanged, 4)
      assert.equal(repeated.created, 0)
    })
    await suite.test('normalization collisions and unsupported identities are quarantined', async () => {
      const duplicated = structuredClone(inventory)
      duplicated.users.push({ ...duplicated.users[0], id: randomUUID(), email: duplicated.users[0].email.toLowerCase() })
      assert.equal(normalizeInventory(duplicated).rejected[0].reason, 'normalization_collision')
      const unsupported = structuredClone(inventory)
      unsupported.users[0].unsupportedIdentity = true
      assert.equal(normalizeInventory(unsupported).rejected[0].reason, 'unsupported_identity')
      unsupported.users[0].unsupportedIdentity = false
      unsupported.users[0].email = 'user@例.jp'
      assert.equal(normalizeInventory(unsupported).rejected[0].reason, 'email_requires_review')
    })
    await suite.test('target email conflict rolls back the entire import batch', async () => {
      const conflict = { ...inventory, users: [
        { ...inventory.users[0], id: randomUUID(), email: 'otherwise-valid@example.com' },
        { ...inventory.users[0], id: randomUUID() },
      ] }
      const result = await importInventory(pool, conflict, true)
      assert.equal(result.committed, false)
      assert.equal(result.rejected.length, 1)
      assert.equal((await pool.query('SELECT count(*)::int AS n FROM "user"')).rows[0].n, 4)
    })
    await suite.test('a bounded source delta updates unchanged imported identities', async () => {
      const delta = structuredClone(inventory)
      delta.snapshotAt = '2026-09-16T01:00:00.000Z'
      delta.users[0].status = 'disabled'
      const result = await importInventory(pool, delta, true)
      assert.equal(result.updated, 1)
      assert.equal(result.unchanged, 3)
      assert.equal((await pool.query('SELECT "accountStatus" FROM "user" WHERE id = $1', [delta.users[0].id])).rows[0].accountStatus, 'disabled')
    })
    await suite.test('local status changes cannot be silently overwritten by reimport', async () => {
      await pool.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['disabled', inventory.users[1].id])
      const result = await importInventory(pool, { ...inventory, snapshotAt: '2026-09-16T02:00:00.000Z', users: [inventory.users[1]] }, true)
      assert.equal(result.committed, false)
      assert.equal(result.rejected[0].reason, 'target_changed_since_import')
      assert.equal((await pool.query('SELECT "accountStatus" FROM "user" WHERE id = $1', [inventory.users[1].id])).rows[0].accountStatus, 'disabled')
    })
    await suite.test('older snapshots cannot reactivate a subsequently disabled identity', async () => {
      const replay = await importInventory(pool, { ...inventory, users: [inventory.users[0]] }, true)
      assert.equal(replay.committed, false)
      assert.equal(replay.rejected[0].reason, 'stale_or_conflicting_snapshot')
      assert.equal((await pool.query('SELECT "accountStatus" FROM "user" WHERE id = $1', [inventory.users[0].id])).rows[0].accountStatus, 'disabled')
    })
  } finally {
    await pool.end()
    await admin.end()
  }
})
