import { Pool } from 'pg'
import { journalFromEnvironment } from './journal-config.mjs'

function argument(name) {
  return process.argv.find((value) => value.startsWith(`--${name}=`))?.slice(name.length + 3)
}

function database(value) {
  const url = new URL(value)
  if (!['postgres:', 'postgresql:'].includes(url.protocol)) throw new Error('Invalid database')
  if (url.hostname !== 'tcw-auth042-postgres') url.searchParams.set('sslmode', 'verify-full')
  return new Pool({ connectionString: url.toString(), max: 3, connectionTimeoutMillis: 5000, statement_timeout: 30000 })
}

async function main() {
  const pool = database(process.env.AUTH_DATABASE_URL)
  let target
  try {
    const journal = journalFromEnvironment(pool)
    const operation = argument('operation') ?? 'inspect'
    const apply = process.argv.includes('--apply')
    const admissionsPaused = process.env.AUTH_ADMISSIONS_PAUSED === 'true'
    if (apply && (!admissionsPaused || process.env.AUTH_JOURNAL_MAINTENANCE !== 'true')) throw new Error('Apply requires explicit paused maintenance')
    if (operation === 'inspect' || (!apply && ['initialize', 'resolve'].includes(operation))) {
      const head = await journal.inspectPending()
      console.log(JSON.stringify({ mode: 'read-only', initialized: Boolean(head), revision: head?.revision, pendingOperation: head && !head.state ? head.intent.operationId : null, identities: head?.state?.users.length }))
    } else if (operation === 'initialize') {
      await journal.initialize({ admissionsPaused })
      console.log(JSON.stringify({ initialized: true }))
    } else if (operation === 'resolve') {
      await journal.resolvePending({ admissionsPaused, authoritativeLiveDatabase: process.env.AUTH_JOURNAL_AUTHORITATIVE_LIVE === 'true', operationId: argument('operation-id') })
      console.log(JSON.stringify({ resolved: true }))
    } else if (operation === 'set-status') {
      const id = argument('id')
      const status = argument('status')
      if (!/^[a-f0-9-]{36}$/.test(id ?? '') || !['active', 'disabled', 'deleted'].includes(status)) throw new Error('Invalid status operation')
      const exists = (await pool.query('SELECT id FROM "user" WHERE id = $1', [id])).rows.length === 1
      if (!exists) throw new Error('Identity not found')
      await journal.assertCurrent()
      if (apply) await journal.mutate('status', () => pool.query('UPDATE "user" SET "accountStatus" = $1, "updatedAt" = now() WHERE id = $2', [status, id]))
      console.log(JSON.stringify({ mode: apply ? 'apply' : 'dry-run', matched: 1, status }))
    } else if (operation === 'restore') {
      if (!process.env.AUTH_RESTORE_DATABASE_URL || process.env.AUTH_RESTORE_DATABASE_URL === process.env.AUTH_DATABASE_URL) throw new Error('Distinct isolated restore target required')
      target = database(process.env.AUTH_RESTORE_DATABASE_URL)
      console.log(JSON.stringify(await journal.restore(target, { admissionsPaused, apply, phase: 'isolated-restore' })))
    } else throw new Error('Unknown journal operation')
  } finally {
    await target?.end()
    await pool.end()
  }
}

main().catch(() => { console.error('Recovery journal operation failed; admissions must remain paused until the independent state is reconciled.'); process.exitCode = 1 })
