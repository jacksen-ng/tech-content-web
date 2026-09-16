import assert from 'node:assert/strict'
import { randomBytes, randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import test from 'node:test'
import { Pool } from 'pg'
import { createRecoveryJournal, createJournalTransport, journalObjectName } from '../auth-tools/recovery-journal.mjs'
import { createAppAuth } from '../lib/server/auth-config.ts'
import { createAuthFacade } from '../lib/server/auth-http.ts'

const connection = process.env.AUTH_TEST_DATABASE_URL
if (!connection || new URL(connection).hostname !== 'tcw-auth042-postgres') throw new Error('Isolated PostgreSQL required')

async function fixture() {
  const admin = new Pool({ connectionString: connection, max: 1 })
  const url = new URL(connection)
  const name = `journal_${randomUUID().replaceAll('-', '')}`
  await admin.query(`CREATE DATABASE "${name}"`)
  await admin.end()
  url.pathname = `/${name}`
  const pool = new Pool({ connectionString: url.toString(), max: 5 })
  for (const name of ['001-better-auth.sql', '002-identity-import.sql', '003-recovery-journal-cursor.sql']) await pool.query(await readFile(new URL(`../auth/migrations/${name}`, import.meta.url), 'utf8'))
  const objects = new Map()
  let fail = ''
  const store = {
    head: async () => [...objects.keys()].sort().slice(0, 2),
    list: async () => [...objects.keys()].sort(),
    get: async (name) => objects.get(name) ?? null,
    put: async (name, value) => {
      if (fail === 'all' || (fail === 'complete' && name.endsWith('-complete.json'))) throw new Error('Injected unavailable storage')
      if (objects.has(name) && objects.get(name) !== value) throw new Error('Immutable conflict')
      objects.set(name, value)
      if (fail === 'lost-response') throw new Error('Response lost after durable write')
    },
  }
  const options = { pool, origin: 'https://journal.example', environment: 'test', key: randomBytes(32).toString('base64'), store }
  const journal = createRecoveryJournal(options)
  const insert = async (id = randomUUID()) => {
    await pool.query('INSERT INTO "user" (id, name, email, "emailVerified", "accountStatus", "createdAt", "updatedAt") VALUES ($1, $2, $3, true, $4, now(), now())', [id, '', `${id}@example.com`, 'active'])
    return id
  }
  return { pool, objects, options, journal, insert, setFailure: (value) => { fail = value } }
}

test('independent encrypted journal protocol with real PostgreSQL serialization', async (suite) => {
  await suite.test('explicit bootstrap and completed mutation preserve identity without plaintext objects', async () => {
    const f = await fixture()
    try {
      await assert.rejects(f.journal.assertCurrent(), /initialization/)
      await assert.rejects(f.journal.initialize({}), /paused/)
      await f.journal.initialize({ admissionsPaused: true })
      await Promise.all([f.journal.assertCurrent(), f.journal.assertCurrent(), f.journal.assertCurrent()])
      const id = await f.journal.mutate('new-user', () => f.insert())
      const current = await f.journal.assertCurrent()
      assert.equal(current.revision, 2)
      assert.equal(current.state.users[0].id, id)
      assert.ok([...f.objects.values()].every((value) => !value.includes(id) && !value.includes('@example.com')))
      await assert.rejects(f.journal.initialize({ admissionsPaused: true }), /already/)
    } finally { await f.pool.end() }
  })

  await suite.test('intent failure prevents mutation; lost upload response is recovered by exact readback', async () => {
    const f = await fixture()
    try {
      await f.journal.initialize({ admissionsPaused: true })
      let called = false
      f.setFailure('all')
      await assert.rejects(f.journal.mutate('new-user', async () => { called = true }), /publication/)
      assert.equal(called, false)
      assert.equal(f.objects.size, 2)
      f.setFailure('lost-response')
      await f.journal.mutate('new-user', () => f.insert())
      assert.equal((await f.journal.latest()).state.users.length, 1)
    } finally { await f.pool.end() }
  })

  await suite.test('post-mutation failure blocks admission and later mutations until exact authoritative resolution', async () => {
    const f = await fixture()
    try {
      await f.journal.initialize({ admissionsPaused: true })
      f.setFailure('complete')
      await assert.rejects(f.journal.mutate('new-user', () => f.insert()), /publication/)
      assert.equal((await f.pool.query('SELECT count(*)::int AS n FROM "user"')).rows[0].n, 1)
      await assert.rejects(f.journal.assertCurrent(), /unresolved/)
      await assert.rejects(f.journal.mutate('new-user', () => f.insert()), /unresolved/)
      const pending = await f.journal.inspectPending()
      f.setFailure('')
      await assert.rejects(f.journal.resolvePending({ admissionsPaused: true, operationId: pending.intent.operationId }), /authoritative/)
      await assert.rejects(f.journal.resolvePending({ admissionsPaused: true, authoritativeLiveDatabase: true, operationId: randomUUID() }), /Exact/)
      await f.journal.resolvePending({ admissionsPaused: true, authoritativeLiveDatabase: true, operationId: pending.intent.operationId })
      assert.equal((await f.journal.assertCurrent()).state.users.length, 1)
    } finally { await f.pool.end() }
  })

  await suite.test('independent instances serialize revisions and capture restrictions', async () => {
    const f = await fixture()
    try {
      await f.journal.initialize({ admissionsPaused: true })
      const other = createRecoveryJournal(f.options)
      const results = await Promise.allSettled([f.journal.mutate('new-user', () => f.insert()), other.mutate('new-user', () => f.insert())])
      assert.ok(results.some((result) => result.status === 'fulfilled'))
      const ids = []
      for (const result of results) {
        if (result.status === 'fulfilled') ids.push(result.value)
        else {
          assert.match(result.reason.message, /busy/)
          ids.push(await other.mutate('new-user', () => f.insert()))
        }
      }
      await f.journal.mutate('disable', () => f.pool.query('UPDATE "user" SET "accountStatus" = $1, "updatedAt" = now() WHERE id = $2', ['disabled', ids[0]]))
      const head = await other.assertCurrent()
      assert.equal(head.revision, 4)
      assert.equal(head.state.users.find((user) => user.id === ids[0]).status, 'disabled')
      await f.pool.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['active', ids[0]])
      await assert.rejects(f.journal.assertCurrent(), /differs/)
      await assert.rejects(f.journal.mutate('new-user', () => f.insert()), /differs/)
    } finally { await f.pool.end() }
  })

  await suite.test('gaps, ciphertext changes, foreign context and revision replay fail closed', async () => {
    const f = await fixture()
    try {
      await f.journal.initialize({ admissionsPaused: true })
      const first = f.objects.get(journalObjectName(1, 'complete'))
      await f.journal.mutate('new-user', () => f.insert())
      const second = f.objects.get(journalObjectName(2, 'complete'))
      f.objects.set(journalObjectName(2, 'complete'), first)
      await assert.rejects(f.journal.latest(), /context/)
      f.objects.set(journalObjectName(2, 'complete'), second)
      const envelope = JSON.parse(second)
      envelope.ciphertext = (envelope.ciphertext.startsWith('A') ? 'B' : 'A') + envelope.ciphertext.slice(1)
      f.objects.set(journalObjectName(2, 'complete'), JSON.stringify(envelope))
      await assert.rejects(f.journal.latest())
      f.objects.set(journalObjectName(2, 'complete'), second)
      await assert.rejects(createRecoveryJournal({ ...f.options, environment: 'preview' }).latest(), /context/)
      f.objects.delete(journalObjectName(1, 'complete'))
      await assert.rejects(f.journal.latest(), /gap/)
    } finally { await f.pool.end() }
  })

  await suite.test('a rejected unchanged operation does not poison later valid mutations', async () => {
    const f = await fixture()
    try {
      await f.journal.initialize({ admissionsPaused: true })
      await assert.rejects(f.journal.mutate('invalid-link', async () => { throw new Error('Expected invalid link') }), /Expected invalid/)
      assert.equal((await f.journal.assertCurrent()).state.users.length, 0)
      await f.journal.mutate('valid-link', () => f.insert())
      assert.equal((await f.journal.assertCurrent()).state.users.length, 1)
    } finally { await f.pool.end() }
  })

  await suite.test('restore publishes target-only tombstones and fences the old live database', async () => {
    const source = await fixture()
    const target = await fixture()
    try {
      const missing = await target.insert()
      await source.journal.initialize({ admissionsPaused: true })
      const id = await source.journal.mutate('new-user', () => source.insert())
      await source.journal.mutate('disable', () => source.pool.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['disabled', id]))
      const report = await source.journal.restore(target.pool, { admissionsPaused: true, phase: 'isolated-restore', apply: true })
      assert.equal(report.committed, true)
      const restored = createRecoveryJournal({ ...source.options, pool: target.pool })
      const head = await restored.assertCurrent()
      assert.equal(head.state.users.find((user) => user.id === missing).status, 'deleted')
      assert.equal(head.state.users.find((user) => user.id === id).status, 'disabled')
      await assert.rejects(source.journal.assertCurrent(), /differs/)
    } finally { await source.pool.end(); await target.pool.end() }
  })

  await suite.test('real facade withholds cookies on journal failure and invalid links do not block the next login', async () => {
    const f = await fixture()
    try {
      const deliveries = []
      const origin = f.options.origin
      const auth = createAppAuth({ database: f.pool, origin, secret: randomUUID() + randomUUID(), audience: 'journal-test', sendMagicLink: async (mail) => { deliveries.push(mail) } })
      const facade = createAuthFacade({ auth, database: f.pool, origin, admit: async () => {}, admissionsPaused: () => false, identityJournal: f.journal })
      const request = (body, cookie = '') => new Request(`${origin}/api/auth/magic-link/verify`, { method: 'POST', headers: { origin, 'content-type': 'application/json', 'x-tcw-action': '1', cookie }, body: JSON.stringify(body) })
      const email = `${randomUUID()}@example.com`
      await f.journal.initialize({ admissionsPaused: true })
      assert.equal((await facade.handle(request({ token: 'A'.repeat(32) }), 'verify')).status, 400)
      await auth.api.signInMagicLink({ body: { email }, headers: new Headers({ origin }) })
      const response = await facade.handle(request({ token: deliveries.at(-1).token }), 'verify')
      assert.equal(response.status, 200)
      assert.ok(response.headers.getSetCookie().length)
      const cookie = response.headers.getSetCookie().map((value) => value.split(';')[0]).join('; ')
      const sessionRequest = new Request(`${origin}/api/auth/session`, { headers: { cookie } })
      assert.equal((await facade.handle(sessionRequest, 'session')).status, 200)
      await auth.api.signInMagicLink({ body: { email }, headers: new Headers({ origin }) })
      f.setFailure('complete')
      const failed = await facade.handle(request({ token: deliveries.at(-1).token }), 'verify')
      assert.equal(failed.status, 503)
      assert.equal(failed.headers.getSetCookie().length, 0)
      assert.equal((await facade.handle(sessionRequest, 'session')).status, 503)
      const pending = await f.journal.inspectPending()
      f.setFailure('')
      await f.journal.resolvePending({ admissionsPaused: true, authoritativeLiveDatabase: true, operationId: pending.intent.operationId })
      assert.equal((await facade.handle(sessionRequest, 'session')).status, 200)
      const oldCursor = (await f.pool.query('SELECT revision, operation_id FROM auth_journal_cursor')).rows[0]
      assert.equal((await facade.handle(request({}, cookie), 'logout')).status, 200)
      const newCursor = (await f.pool.query('SELECT revision, operation_id FROM auth_journal_cursor')).rows[0]
      assert.notEqual(newCursor.operation_id, oldCursor.operation_id)
      await f.pool.query('UPDATE auth_journal_cursor SET revision = $1, operation_id = $2', [oldCursor.revision, oldCursor.operation_id])
      await assert.rejects(f.journal.assertCurrent(), /cursor differs/)
    } finally { await f.pool.end() }
  })

  await suite.test('identical-directory restore fences the old database and works with an unavailable source', async () => {
    const source = await fixture()
    const target = await fixture()
    try {
      await source.journal.initialize({ admissionsPaused: true })
      await source.journal.mutate('new-user', () => source.insert())
      const offline = { options: source.pool.options, connect: async () => { throw new Error('Source unavailable') } }
      const recovery = createRecoveryJournal({ ...source.options, pool: offline })
      await recovery.restore(target.pool, { admissionsPaused: true, phase: 'isolated-restore', apply: true })
      await createRecoveryJournal({ ...source.options, pool: target.pool }).assertCurrent()
      await assert.rejects(source.journal.assertCurrent(), /cursor differs/)
      await assert.rejects(source.journal.restore(source.pool, { admissionsPaused: true, apply: true }), /Distinct/)
      const alias = { options: { connectionString: `${connection}?application_name=alias` } }
      const sameSource = { options: { connectionString: connection } }
      await assert.rejects(createRecoveryJournal({ ...source.options, pool: sameSource }).restore(alias, { admissionsPaused: true, apply: true }), /Distinct/)
    } finally { await source.pool.end(); await target.pool.end() }
  })
})

test('journal transport fixes destination, rejects redirects and bounds remote response', async () => {
  const secret = 'fixture-journal-transport-secret-at-least-32'
  let request
  const transport = createJournalTransport({ backendURL: 'https://backend.example', secret, fetcher: async (url, options) => {
    request = { url, options }
    return Response.json({ keys: [] })
  } })
  assert.deepEqual(await transport.list(), [])
  assert.equal(request.url, 'https://backend.example/internal/auth-journal')
  assert.equal(request.options.redirect, 'error')
  assert.equal(request.options.headers.authorization, `Bearer ${secret}`)
  assert.throws(() => createJournalTransport({ backendURL: 'http://backend.example', secret }))
  const oversized = createJournalTransport({ backendURL: 'https://backend.example', secret, fetcher: async () => new Response('a'.repeat(2_000_001)) })
  await assert.rejects(oversized.get('000000000001-intent.json'), /Oversized/)
})
