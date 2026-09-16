import assert from 'node:assert/strict'
import { randomBytes, randomUUID } from 'node:crypto'
import { mkdtemp, readFile, stat, writeFile } from 'node:fs/promises'
import test from 'node:test'
import { Pool } from 'pg'
import { readInventory, writeInventory } from '../auth-tools/encrypted-inventory.mjs'
import { exportSource } from '../auth-tools/source-export.mjs'
import { normalizeInventory } from '../auth-tools/identity-import.mjs'

const connection = process.env.AUTH_TEST_DATABASE_URL
if (!connection || new URL(connection).hostname !== 'tcw-auth042-postgres') throw new Error('Isolated PostgreSQL is required')

test('encrypted export preserves identity and detects lost source identities', async (suite) => {
  const admin = new Pool({ connectionString: connection, max: 1 })
  const databaseName = `export_${randomUUID().replaceAll('-', '')}`
  await admin.query(`CREATE DATABASE "${databaseName}"`)
  const url = new URL(connection)
  url.pathname = `/${databaseName}`
  const pool = new Pool({ connectionString: url.toString(), max: 1 })
  const directory = await mkdtemp('/tmp/auth-export-')
  const key = randomBytes(32).toString('base64')
  const sourceId = randomUUID()
  const missingId = randomUUID()
  let inventory
  try {
    await pool.query('CREATE SCHEMA auth')
    await pool.query('CREATE TABLE auth.users (id uuid, email text, email_confirmed_at timestamptz, banned_until timestamptz, deleted_at timestamptz, created_at timestamptz, is_anonymous boolean, is_sso_user boolean)')
    await pool.query('CREATE TABLE auth.identities (user_id uuid, provider text)')
    await pool.query("INSERT INTO auth.users VALUES ($1, 'banned@example.com', now(), now() + interval '1 day', NULL, now(), false, false)", [sourceId])
    await pool.query("INSERT INTO auth.identities VALUES ($1, 'email')", [sourceId])
    await suite.test('read-only source snapshot exports minimal fields and carries deletion tombstones', async () => {
      const previous = { version: 1, snapshotAt: '2026-01-01T00:00:00Z', users: [{ id: missingId, email: 'missing@example.com', emailVerified: true, status: 'active', createdAt: '2025-01-01T00:00:00Z' }] }
      inventory = await exportSource(pool, previous)
      assert.equal(inventory.users.length, 2)
      assert.equal(inventory.users.find((user) => user.id === sourceId).status, 'disabled')
      assert.equal(inventory.users.find((user) => user.id === missingId).status, 'deleted')
      assert.deepEqual(normalizeInventory(inventory).rejected, [])
      assert.equal((await pool.query('SELECT count(*)::int AS n FROM auth.users')).rows[0].n, 1)
    })
    await suite.test('encrypted export is restrictive, round-trips, and refuses overwrite', async () => {
      await writeInventory(`${directory}/inventory.enc`, inventory, key)
      assert.deepEqual(await readInventory(`${directory}/inventory.enc`, key), inventory)
      assert.equal((await stat(`${directory}/inventory.enc`)).mode & 0o777, 0o600)
      assert.equal((await readFile(`${directory}/inventory.enc`, 'utf8')).includes('banned@example.com'), false)
      await assert.rejects(writeInventory(`${directory}/inventory.enc`, inventory, key))
      await assert.rejects(readInventory(`${directory}/inventory.enc`, randomBytes(32).toString('base64')))
    })
    await suite.test('authenticated encryption rejects ciphertext tampering', async () => {
      const envelope = JSON.parse(await readFile(`${directory}/inventory.enc`, 'utf8'))
      const bytes = Buffer.from(envelope.ciphertext, 'base64')
      bytes[0] ^= 1
      envelope.ciphertext = bytes.toString('base64')
      await writeFile(`${directory}/tampered.enc`, JSON.stringify(envelope))
      await assert.rejects(readInventory(`${directory}/tampered.enc`, key))
    })
    await suite.test('non-email source identities remain quarantined', async () => {
      await pool.query("INSERT INTO auth.identities VALUES ($1, 'google')", [sourceId])
      const unsupported = await exportSource(pool)
      assert.equal(normalizeInventory(unsupported).rejected[0].reason, 'unsupported_identity')
    })
  } finally {
    await pool.end()
    await admin.end()
  }
})
