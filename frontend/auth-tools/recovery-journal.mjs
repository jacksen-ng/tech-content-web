import { createHash, randomUUID } from 'node:crypto'
import { encryptInventory, decryptInventory } from './encrypted-inventory.mjs'
import { captureRecoveryState, captureRecoveryStateFromClient, reconcileRestore } from './recovery.mjs'

const digest = (value) => createHash('sha256').update(value).digest('hex')
const stateDigest = (state) => digest(JSON.stringify(state.users))
const ceiling = 999999999999
export const journalObjectName = (revision, kind) => `${String(ceiling - revision).padStart(12, '0')}-${kind}.json`
const nameFor = journalObjectName
const objectPattern = /^([0-9]{12})-(intent|complete)\.json$/
const maxBytes = 2_000_000

export function createJournalTransport({ backendURL, secret, fetcher = fetch, allowLocalHttp = false }) {
  const target = new URL(backendURL)
  const local = allowLocalHttp && target.protocol === 'http:' && ['backend', 'localhost', '127.0.0.1'].includes(target.hostname)
  if (target.origin !== backendURL || (target.protocol !== 'https:' && !local) || secret.length < 32) throw new Error('Invalid recovery transport')
  async function request(name = '', value) {
    const response = await fetcher(`${target.origin}/internal/auth-journal${name === '?head=true' ? name : name ? `/${name}` : ''}`, {
      method: value === undefined ? 'GET' : 'POST',
      headers: { authorization: `Bearer ${secret}`, 'content-type': 'application/octet-stream' },
      ...(value === undefined ? {} : { body: value }),
      signal: AbortSignal.timeout(10000), redirect: 'error', cache: 'no-store',
    })
    if (response.status === 404 && value === undefined && name) return null
    if (!response.ok) throw new Error('Recovery transport unavailable')
    const reader = response.body?.getReader()
    if (!reader) return ''
    let length = 0
    const chunks = []
    try {
      for (;;) {
        const { value: chunk, done } = await reader.read()
        if (done) break
        length += chunk.length
        if (length > maxBytes) { await reader.cancel(); throw new Error('Oversized recovery response') }
        chunks.push(chunk)
      }
      return Buffer.concat(chunks).toString('utf8')
    } finally { reader.releaseLock() }
  }
  return {
    head: async () => JSON.parse(await request('?head=true')).keys,
    list: async () => JSON.parse(await request()).keys,
    get: (name) => request(name),
    put: (name, value) => request(name, value),
  }
}

export function createRecoveryJournal({ pool, origin, environment, key, store }) {
  const parsed = new URL(origin)
  if (parsed.origin !== origin || !['production', 'preview', 'test'].includes(environment)) throw new Error('Invalid recovery journal context')
  if (parsed.protocol !== 'https:' && !(environment === 'test' && parsed.protocol === 'http:' && parsed.hostname === 'localhost')) throw new Error('HTTPS journal origin required')
  if (Buffer.from(key ?? '', 'base64').length !== 32) throw new Error('Independent journal encryption key required')

  async function locked(work, database = pool, shared = false) {
    const client = await database.connect()
    try {
      await client.query('BEGIN')
      const acquired = (await client.query(shared ? 'SELECT pg_try_advisory_xact_lock_shared(4242042) AS acquired' : 'SELECT pg_try_advisory_xact_lock(4242042) AS acquired')).rows[0].acquired
      if (!acquired) throw new Error('Recovery journal busy')
      const result = await work(client)
      await client.query('COMMIT')
      return result
    } catch (error) {
      await client.query('ROLLBACK').catch(() => {})
      throw error
    } finally { client.release() }
  }

  function decode(encoded, revision, kind) {
    if (!encoded || Buffer.byteLength(encoded) > maxBytes) throw new Error('Missing or oversized journal object')
    const value = decryptInventory(encoded, key)
    if (value.version !== 1 || value.kind !== kind || value.revision !== revision || value.origin !== origin || value.environment !== environment || !/^[0-9a-f-]{36}$/.test(value.operationId)) throw new Error('Journal context mismatch')
    return value
  }

  async function inspect(allowPending = false) {
    const keys = await store.head()
    if (!Array.isArray(keys) || keys.length > 2 || new Set(keys).size !== keys.length || keys.some((name) => !objectPattern.test(name))) throw new Error('Invalid journal listing')
    if (!keys.length) return null
    const revision = Math.max(...keys.map((name) => ceiling - Number(name.slice(0, 12))))
    if (!Number.isSafeInteger(revision) || revision < 1 || revision >= ceiling) throw new Error('Invalid journal revision')
    const names = new Set(keys)
    if (!names.has(nameFor(revision, 'intent'))) throw new Error('Recovery journal gap')
    const intentBytes = await store.get(nameFor(revision, 'intent'))
    const intent = decode(intentBytes, revision, 'intent')
    if (revision === 1) {
      if (intent.previousDigest !== null) throw new Error('Invalid journal baseline')
    } else {
      const predecessor = await store.get(nameFor(revision - 1, 'complete'))
      if (!predecessor || digest(predecessor) !== intent.previousDigest) throw new Error('Recovery journal predecessor gap')
      decode(predecessor, revision - 1, 'complete')
    }
    const completed = names.has(nameFor(revision, 'complete'))
    if (!completed) {
      if (!allowPending) throw new Error('Recovery journal has an unresolved operation')
      return { revision, intent, intentBytes, state: null, digest: null }
    }
    const bytes = await store.get(nameFor(revision, 'complete'))
    const complete = decode(bytes, revision, 'complete')
    if (complete.operationId !== intent.operationId || complete.intentDigest !== digest(intentBytes) || complete.state?.origin !== origin || complete.state?.kind !== 'auth-recovery-state' || complete.state?.complete !== true || !Array.isArray(complete.state?.users) || !Number.isFinite(Date.parse(complete.state?.snapshotAt)) || Date.parse(complete.state.snapshotAt) > Date.now() + 5000) throw new Error('Invalid completed recovery state')
    return { revision, intent, intentBytes, state: complete.state, digest: digest(bytes) }
  }

  async function publish(name, encoded) {
    if (Buffer.byteLength(encoded) > maxBytes) throw new Error('Recovery journal capacity exceeded')
    for (let attempt = 0; attempt < 2; attempt += 1) {
      try {
        await store.put(name, encoded)
        if (await store.get(name) === encoded) return
        throw new Error('Recovery journal write conflict')
      } catch {
        const actual = await store.get(name).catch(() => null)
        if (actual === encoded) return
        if (actual !== null) throw new Error('Recovery journal write conflict')
      }
    }
    throw new Error('Recovery journal publication failed')
  }

  async function current(client) {
    const head = await inspect()
    if (!head?.state) throw new Error('Recovery journal initialization required')
    const actual = await captureRecoveryStateFromClient(client, origin)
    if (stateDigest(actual) !== stateDigest(head.state)) throw new Error('Database identity state differs from independent journal')
    const cursor = (await client.query('SELECT revision, operation_id FROM auth_journal_cursor WHERE singleton = true')).rows[0]
    if (Number(cursor?.revision) !== head.revision || cursor?.operation_id !== head.intent.operationId) throw new Error('Database journal cursor differs from independent journal')
    return head
  }

  async function advanceCursor(database, intent) {
    await database.query('INSERT INTO auth_journal_cursor (singleton, revision, operation_id) VALUES (true, $1, $2) ON CONFLICT (singleton) DO UPDATE SET revision = EXCLUDED.revision, operation_id = EXCLUDED.operation_id', [intent.revision, intent.operationId])
  }

  async function complete(intent, intentBytes, state) {
    const encoded = encryptInventory({ ...intent, kind: 'complete', intentDigest: digest(intentBytes), state }, key)
    await publish(nameFor(intent.revision, 'complete'), encoded)
    return state
  }

  async function operation(kind, work, bootstrap = false) {
    return locked(async (client) => {
      const previous = bootstrap ? await inspect() : await current(client)
      if (bootstrap && previous) throw new Error('Journal already initialized')
      const revision = (previous?.revision ?? 0) + 1
      if (revision >= ceiling) throw new Error('Journal revision exhausted')
      const intent = { version: 1, kind: 'intent', origin, environment, revision, operationId: randomUUID(), operation: kind, previousDigest: previous?.digest ?? null }
      const encoded = encryptInventory(intent, key)
      await publish(nameFor(revision, 'intent'), encoded)
      await advanceCursor(pool, intent)
      let result
      try { result = await work() }
      catch (error) {
        const unchanged = await captureRecoveryStateFromClient(client, origin)
        if (previous?.state && stateDigest(unchanged) === stateDigest(previous.state)) await complete(intent, encoded, unchanged)
        throw error
      }
      await complete(intent, encoded, await captureRecoveryStateFromClient(client, origin))
      return result
    })
  }

  return {
    mutate: (kind, work) => operation(kind, work),
    assertCurrent: () => locked(current, pool, true),
    latest: async () => {
      const head = await inspect()
      if (!head?.state) throw new Error('Recovery journal initialization required')
      return head
    },
    initialize: async (options) => {
      if (options?.admissionsPaused !== true) throw new Error('Journal bootstrap requires paused admissions')
      return operation('bootstrap', async () => {}, true)
    },
    resolvePending: async (options) => {
      if (options?.admissionsPaused !== true || options?.authoritativeLiveDatabase !== true) throw new Error('Pending journal requires live authoritative maintenance')
      return locked(async (client) => {
        const head = await inspect(true)
        if (!head || head.state || head.intent.operationId !== options.operationId) throw new Error('Exact pending operation required')
        const cursor = (await client.query('SELECT revision, operation_id FROM auth_journal_cursor WHERE singleton = true')).rows[0]
        if (Number(cursor?.revision) !== head.revision || cursor?.operation_id !== head.intent.operationId) throw new Error('Pending operation is not bound to this database')
        return complete(head.intent, head.intentBytes, await captureRecoveryStateFromClient(client, origin))
      })
    },
    inspectPending: () => inspect(true),
    restore: async (targetPool, options) => {
      if (options?.admissionsPaused !== true) throw new Error('Restore requires paused admissions')
      const identity = (database) => {
        const url = new URL(database.options.connectionString)
        return `${url.hostname.replace(/-pooler(?=\.)/, '')}:${url.port || '5432'}${decodeURIComponent(url.pathname)}`
      }
      if (targetPool === pool || identity(targetPool) === identity(pool)) throw new Error('Distinct isolated restore database required')
      return locked(async () => {
        const head = await inspect()
        if (!head?.state) throw new Error('Current independent state required')
        const reconcile = () => reconcileRestore(targetPool, head.state, { ...options, origin, minimumSnapshotAt: head.state.snapshotAt })
        if (options.apply !== true) return reconcile()
        const intent = { version: 1, kind: 'intent', origin, environment, revision: head.revision + 1, operationId: randomUUID(), operation: 'restore', previousDigest: head.digest }
        const encoded = encryptInventory(intent, key)
        await publish(nameFor(intent.revision, 'intent'), encoded)
        const result = await reconcile()
        await advanceCursor(targetPool, intent)
        await complete(intent, encoded, await captureRecoveryState(targetPool, origin))
        return result
      }, targetPool)
    },
  }
}
