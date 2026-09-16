import assert from 'node:assert/strict'
import { randomBytes, randomUUID } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { mkdtemp } from 'node:fs/promises'
import test from 'node:test'
import { Pool } from 'pg'
import { createAppAuth } from '../lib/server/auth-config.ts'
import { importInventory } from '../auth-tools/identity-import.mjs'
import { captureRecoveryState, reconcileRestore } from '../auth-tools/recovery.mjs'
import { readInventory, writeInventory } from '../auth-tools/encrypted-inventory.mjs'

const connection = process.env.AUTH_TEST_DATABASE_URL
if (!connection || new URL(connection).hostname !== 'tcw-auth042-postgres') throw new Error('Isolated PostgreSQL required')

test('isolated database-copy recovery does not resurrect revoked access', async (suite) => {
  const admin = new Pool({ connectionString: connection, max: 1 })
  const suffix = randomUUID().replaceAll('-', '')
  const sourceName = `recovery_source_${suffix}`
  const restoreName = `recovery_target_${suffix}`
  await admin.query(`CREATE DATABASE "${sourceName}"`)
  const sourceUrl = new URL(connection)
  sourceUrl.pathname = `/${sourceName}`
  execFileSync(process.execPath, ['auth-tools/migrate.mjs', '--apply'], { env: { ...process.env, AUTH_DATABASE_URL: sourceUrl.toString() } })
  let source = new Pool({ connectionString: sourceUrl.toString(), max: 1 })
  let restored
  const id = randomUUID()
  const newId = randomUUID()
  const orphanId = randomUUID()
  const origin = 'https://recovery-proof.example'
  const secret = randomUUID() + randomUUID()
  const imported = { id, email: 'imported@example.com', emailVerified: true, status: 'active', createdAt: '2025-01-01T00:00:00.000Z' }
  const headers = new Headers({ origin })
  const mailbox = []
  const authFor = (database, signingSecret = secret) => createAppAuth({ database, origin, secret: signingSecret, audience: 'recovery-proof', sendMagicLink: async (delivery) => { mailbox.push(delivery) } })
  const signIn = async (auth, email) => {
    await auth.api.signInMagicLink({ body: { email }, headers })
    return auth.api.magicLinkVerify({ query: { token: mailbox.at(-1).token }, headers, asResponse: true })
  }
  const cookieOf = (response) => response.headers.getSetCookie().map((cookie) => cookie.split(';')[0]).join('; ')
  try {
    await importInventory(source, { version: 1, snapshotAt: '2026-01-01T00:00:00Z', users: [imported] }, true)
    const originalAuth = authFor(source)
    const oldCookie = cookieOf(await signIn(originalAuth, imported.email))
    const originalJwt = await originalAuth.api.getToken({ headers: new Headers({ cookie: oldCookie }) })
    const originalKid = JSON.parse(Buffer.from(originalJwt.token.split('.')[0], 'base64url')).kid
    await originalAuth.api.signInMagicLink({ body: { email: imported.email }, headers })
    const oldLink = mailbox.at(-1).token
    await source.end()
    await admin.query(`CREATE DATABASE "${restoreName}" WITH TEMPLATE "${sourceName}"`)
    source = new Pool({ connectionString: sourceUrl.toString(), max: 1 })
    const restoreUrl = new URL(connection)
    restoreUrl.pathname = `/${restoreName}`
    restored = new Pool({ connectionString: restoreUrl.toString(), max: 1 })
    const restoredAuth = authFor(restored)
    assert.equal((await restoredAuth.api.getSession({ headers: new Headers({ cookie: oldCookie }) })).user.id, id)
    const minimumSnapshotAt = new Date(Date.now() - 1000).toISOString()
    await source.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['disabled', id])
    await source.query('INSERT INTO "user" (id, name, email, "emailVerified", "accountStatus", "createdAt", "updatedAt") VALUES ($1, $2, $3, true, $4, now(), now())', [newId, '', 'new-only@example.com', 'active'])
    await restored.query('INSERT INTO "user" (id, name, email, "emailVerified", "accountStatus", "createdAt", "updatedAt") VALUES ($1, $2, $3, true, $4, now(), now())', [orphanId, '', 'absent-from-current-state@example.com', 'active'])
    const state = await captureRecoveryState(source, origin)
    const recoveryOptions = { minimumSnapshotAt, origin }
    const directory = await mkdtemp('/tmp/auth-recovery-')
    const key = randomBytes(32).toString('base64')
    await writeInventory(`${directory}/current.enc`, state, key)
    const independent = await readInventory(`${directory}/current.enc`, key)
    await suite.test('missing, stale, mismatched-key or conflicting state prevents recovery', async () => {
      await assert.rejects(readInventory(`${directory}/current.enc`, randomBytes(32).toString('base64')))
      await assert.rejects(reconcileRestore(restored, undefined, recoveryOptions))
      await assert.rejects(reconcileRestore(restored, { ...independent, origin: 'https://another.example' }, recoveryOptions))
      await assert.rejects(reconcileRestore(restored, { ...independent, snapshotAt: '2020-01-01T00:00:00Z' }, recoveryOptions))
      await assert.rejects(reconcileRestore(restored, independent, { ...recoveryOptions, apply: true, phase: 'isolated-restore', admissionsPaused: false }))
      const conflict = structuredClone(independent)
      conflict.users = [conflict.users.find((user) => user.id === newId), conflict.users.find((user) => user.id === id)]
      conflict.users[1].createdAt = '2010-01-01T00:00:00.000Z'
      await assert.rejects(reconcileRestore(restored, conflict, { ...recoveryOptions, apply: true, phase: 'isolated-restore', admissionsPaused: true }))
      assert.equal((await restored.query('SELECT count(*)::int AS n FROM "user" WHERE id = $1', [newId])).rows[0].n, 0)
      assert.equal((await restored.query('SELECT "accountStatus" FROM "user" WHERE id = $1', [id])).rows[0].accountStatus, 'active')
      assert.equal((await restoredAuth.api.getSession({ headers: new Headers({ cookie: oldCookie }) })).user.id, id)
    })
    await suite.test('newer or conflicting target import metadata and reversed identity mappings are rejected', async () => {
      const mapping = independent.users.find((user) => user.id === id).sourceImport
      try {
        await restored.query('UPDATE auth_import SET snapshot_at = $1 WHERE source_id = $2', [new Date(Date.parse(mapping.snapshotAt) + 1000), id])
        await assert.rejects(reconcileRestore(restored, independent, recoveryOptions))
        await restored.query('UPDATE auth_import SET snapshot_at = $1, record_hash = $2 WHERE source_id = $3', [mapping.snapshotAt, '0'.repeat(64), id])
        await assert.rejects(reconcileRestore(restored, independent, recoveryOptions))
        await restored.query('UPDATE auth_import SET record_hash = $1, user_id = $2 WHERE source_id = $3', [mapping.recordHash, orphanId, id])
        for (const apply of [false, true]) {
          await assert.rejects(reconcileRestore(restored, independent, { ...recoveryOptions, apply, phase: 'isolated-restore', admissionsPaused: true }))
        }
        assert.equal((await restored.query('SELECT count(*)::int AS n FROM "user" WHERE id = $1', [newId])).rows[0].n, 0)
      } finally {
        await restored.query('UPDATE auth_import SET snapshot_at = $1, record_hash = $2, user_id = $3 WHERE source_id = $3', [mapping.snapshotAt, mapping.recordHash, id])
      }
    })
    await suite.test('dry-run reports changes without changing identities or credentials', async () => {
      const result = await reconcileRestore(restored, independent, recoveryOptions)
      assert.equal(result.committed, false)
      assert.equal(result.created, 1)
      assert.equal(result.suppressedAbsent, 1)
      assert.equal(result.expiredSessions, 1)
      assert.equal(result.expiredLinks, 1)
      assert.equal((await restored.query('SELECT count(*)::int AS n FROM "user" WHERE id = $1', [newId])).rows[0].n, 0)
      assert.equal((await restoredAuth.api.getSession({ headers: new Headers({ cookie: oldCookie }) })).user.id, id)
    })
    await suite.test('apply replays current status, restores post-backup identity and expires all old credentials', async () => {
      const result = await reconcileRestore(restored, independent, { ...recoveryOptions, apply: true, phase: 'isolated-restore', admissionsPaused: true })
      assert.equal(result.committed, true)
      assert.equal(await restoredAuth.api.getSession({ headers: new Headers({ cookie: oldCookie }) }), null)
      assert.notEqual((await restoredAuth.api.magicLinkVerify({ query: { token: oldLink }, headers, asResponse: true })).status, 200)
      assert.equal((await signIn(restoredAuth, imported.email)).status, 403)
      const rows = (await restored.query('SELECT id, "accountStatus" FROM "user"')).rows
      assert.equal(rows.find((row) => row.id === id).accountStatus, 'disabled')
      assert.equal(rows.find((row) => row.id === orphanId).accountStatus, 'deleted')
      assert.equal(rows.find((row) => row.id === newId).accountStatus, 'active')
      assert.equal((await restored.query('SELECT user_id FROM auth_import')).rows[0].user_id, id)
    })
    await suite.test('matching key material signs after relogin; mismatched material cannot reuse backup keys', async () => {
      const newSession = await signIn(restoredAuth, 'new-only@example.com')
      assert.equal(newSession.status, 200)
      assert.equal((await newSession.clone().json()).user.id, newId)
      const jwt = await restoredAuth.api.getToken({ headers: new Headers({ cookie: cookieOf(newSession) }) })
      assert.equal(JSON.parse(Buffer.from(jwt.token.split('.')[0], 'base64url')).kid, originalKid)
      const wrongAuth = authFor(restored, randomUUID() + randomUUID())
      const wrongSession = await signIn(wrongAuth, 'new-only@example.com')
      assert.equal(wrongSession.status, 200)
      await assert.rejects(wrongAuth.api.getToken({ headers: new Headers({ cookie: cookieOf(wrongSession) }) }))
    })
  } finally {
    await source.end()
    if (restored) await restored.end()
    await admin.end()
  }
})
