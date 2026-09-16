import assert from 'node:assert/strict'
import { createHmac, randomUUID } from 'node:crypto'
import { spawn } from 'node:child_process'
import test from 'node:test'
import { Pool } from 'pg'
import { getMigrations } from 'better-auth/db/migration'
import { createAppAuth } from '../lib/server/auth-config.ts'
import { redisCommand } from './redis-fixture.mjs'

const connection = process.env.AUTH_TEST_DATABASE_URL
if (!connection || new URL(connection).hostname !== 'tcw-auth042-postgres') throw new Error('Isolated PostgreSQL required')

test('production runtime admission and mail transport boundaries', { timeout: 45000 }, async (suite) => {
  const originalFetch = globalThis.fetch
  const savedEnv = { ...process.env }
  const admin = new Pool({ connectionString: connection, max: 1 })
  const name = `runtime_${randomUUID().replaceAll('-', '')}`
  await admin.query(`CREATE DATABASE "${name}"`)
  const url = new URL(connection)
  url.pathname = `/${name}`
  const database = new Pool({ connectionString: url.toString(), max: 1 })
  const origin = 'http://localhost:3420'
  let mailMode = 'success'
  let redisMode = 'success'
  let calls = []
  let lastAdmission
  let timeouts = 0
  globalThis.fetch = async (input, init) => {
    const target = new URL(input)
    if (target.hostname === 'runtime-redis.invalid') {
      assert.equal(new Headers(init.headers).get('authorization'), 'Bearer fixture-redis')
      if (redisMode === 'outage') throw new Error('Injected Redis outage')
      if (redisMode === 'malformed') return Response.json({ result: 'unexpected' })
      lastAdmission = JSON.parse(init.body)
      return Response.json({ result: await redisCommand(...lastAdmission) })
    }
    assert.equal(target.toString(), 'https://api.resend.com/emails')
    assert.equal(new Headers(init.headers).get('authorization'), 'Bearer fixture-resend')
    const body = JSON.parse(init.body)
    assert.ok(body.to.every((email) => email.endsWith('@example.com')))
    calls.push({ headers: new Headers(init.headers), body })
    if (mailMode === 'rejected') return Response.json({ error: 'private provider detail' }, { status: 500 })
    if (mailMode === 'missing-id') return Response.json({})
    if (mailMode === 'timeout') {
      return new Promise((_resolve, reject) => {
        const keepAlive = setInterval(() => {}, 1000)
        init.signal.addEventListener('abort', () => {
          clearInterval(keepAlive)
          timeouts += 1
          reject(init.signal.reason)
        }, { once: true })
      })
    }
    return Response.json({ id: randomUUID() })
  }
  const request = (email, ip = '192.0.2.1') => new Request(`${origin}/api/auth/magic-link/request`, {
    method: 'POST',
    headers: { origin, 'content-type': 'application/json', 'x-tcw-action': '1', 'x-forwarded-for': ip },
    body: JSON.stringify({ email }),
  })
  const fresh = async (cap = '200') => {
    mailMode = 'success'
    redisMode = 'success'
    calls = []
    Object.assign(process.env, {
      AUTH_MODE: 'better-auth', AUTH_DATABASE_URL: url.toString(), BETTER_AUTH_URL: origin,
      BETTER_AUTH_SECRET: randomUUID() + randomUUID(), AUTH_JWT_AUDIENCE: 'fixture-backend',
      AUTH_REDIS_REST_URL: 'https://runtime-redis.invalid', AUTH_REDIS_REST_TOKEN: 'fixture-redis',
      AUTH_MAIL_DAILY_LIMIT: cap, AUTH_MAIL_FROM: 'login@auth.jacksen-ng.com', RESEND_API_KEY: 'fixture-resend', VERCEL: '1',
    })
    const authRuntimeModule = await import(`../lib/server/auth-runtime.ts?proof=${randomUUID()}`)
    return authRuntimeModule.getAuthRuntime()
  }
  try {
    const auth = createAppAuth({ database, origin, secret: randomUUID() + randomUUID(), audience: 'fixture', sendMagicLink: async () => {} })
    await (await getMigrations(auth.options)).runMigrations()
    await suite.test('canonical mail fragment and idempotency key are fixed by the server; cooldown sends no second email', async () => {
      const runtime = await fresh()
      try {
        assert.equal((await runtime.facade.handle(request(' CANONICAL@example.com '), 'request')).status, 200)
        assert.equal(calls.length, 1)
        assert.deepEqual(calls[0].body.to, ['canonical@example.com'])
        const link = new URL(calls[0].body.text.match(/http:\/\/localhost:3420\/auth\/callback#[^\s]+/)[0])
        assert.equal(link.search, '')
        const token = new URLSearchParams(link.hash.slice(1)).get('token')
        const digest = createHmac('sha256', process.env.BETTER_AUTH_SECRET).update(token).digest('hex')
        assert.equal(calls[0].headers.get('idempotency-key'), `login-${digest}`)
        assert.equal((await runtime.facade.handle(request('canonical@example.com'), 'request')).status, 429)
        assert.equal(calls.length, 1)
      } finally { await runtime.auth.options.database.end() }
    })
    await suite.test('configured lower mail cap is atomic across concurrent requests', async () => {
      const runtime = await fresh('3')
      try {
        const responses = await Promise.all(Array.from({ length: 40 }, (_, i) => runtime.facade.handle(request(`lower-${i}@example.com`, `192.0.2.${i + 1}`), 'request')))
        assert.equal(responses.filter((response) => response.status === 200).length, 3)
        assert.equal(responses.filter((response) => response.status === 429).length, 37)
        assert.equal(calls.length, 3)
      } finally { await runtime.auth.options.database.end() }
    })
    await suite.test('email hourly and trusted IP budgets apply independently', async () => {
      let runtime = await fresh()
      try {
        for (let i = 0; i < 6; i += 1) {
          const response = await runtime.facade.handle(request('hourly@example.com', `192.0.2.${i + 1}`), 'request')
          assert.equal(response.status, i < 5 ? 200 : 429)
          await redisCommand('SET', lastAdmission[3], 0, 'EX', 60)
        }
        assert.equal(calls.length, 5)
      } finally { await runtime.auth.options.database.end() }
      runtime = await fresh()
      try {
        const responses = await Promise.all(Array.from({ length: 21 }, (_, i) => runtime.facade.handle(request(`ip-budget-${i}@example.com`), 'request')))
        assert.equal(responses.filter((response) => response.status === 200).length, 20)
        assert.equal(responses.filter((response) => response.status === 429).length, 1)
        assert.equal(calls.length, 20)
      } finally { await runtime.auth.options.database.end() }
    })
    await suite.test('independent runtime processes share the same configured budget', { timeout: 10000 }, async () => {
      const runtime = await fresh('3')
      try {
        const results = await Promise.all(Array.from({ length: 4 }, (_, i) => new Promise((resolve, reject) => {
          const child = spawn(process.execPath, ['--experimental-strip-types', 'auth-tests/admission-worker.mjs'], { env: { ...process.env }, stdio: ['pipe', 'pipe', 'pipe'] })
          let output = ''
          child.stdout.on('data', (chunk) => { output += chunk })
          child.stderr.resume()
          child.on('error', reject)
          child.on('close', (code) => {
            if (code !== 0) return reject(new Error('Isolated admission worker failed'))
            try { resolve(JSON.parse(output)) } catch { reject(new Error('Invalid isolated admission output')) }
          })
          child.stdin.end(JSON.stringify({ email: `worker-${i}@example.com`, ip: `192.0.2.${i + 1}` }))
        })))
        assert.equal(results.filter((result) => result.status === 200).length, 3)
        assert.equal(results.filter((result) => result.status === 429).length, 1)
        assert.equal(results.reduce((sum, result) => sum + result.deliveries, 0), 3)
      } finally { await runtime.auth.options.database.end() }
    })
    await suite.test('disabled and new accounts receive the same generic request response', async () => {
      const runtime = await fresh()
      try {
        await database.query('INSERT INTO "user" (id, name, email, "emailVerified", "accountStatus", "createdAt", "updatedAt") VALUES ($1, $2, $3, true, $4, now(), now())', [randomUUID(), '', 'disabled-runtime@example.com', 'disabled'])
        const results = []
        for (const email of ['disabled-runtime@example.com', 'unknown-runtime@example.com']) {
          const response = await runtime.facade.handle(request(email), 'request')
          results.push({ status: response.status, body: await response.json() })
        }
        assert.deepEqual(results[0], { status: 200, body: { accepted: true } })
        assert.deepEqual(results[1], results[0])
      } finally { await runtime.auth.options.database.end() }
    })
    await suite.test('configured cap above 200 cannot raise the global ceiling', async () => {
      const runtime = await fresh('500')
      try {
        const responses = await Promise.all(Array.from({ length: 201 }, (_, i) => runtime.facade.handle(request(`ceiling-${i}@example.com`, `192.0.2.${i + 1}`), 'request')))
        assert.equal(responses.filter((response) => response.status === 200).length, 200)
        assert.equal(responses.filter((response) => response.status === 429).length, 1)
        assert.equal(calls.length, 200)
      } finally { await runtime.auth.options.database.end() }
    })
    await suite.test('Redis outages and invalid configured caps never reach mail delivery', async () => {
      const runtime = await fresh()
      try {
        for (const mode of ['outage', 'malformed']) {
          redisMode = mode
          assert.equal((await runtime.facade.handle(request(`redis-${mode}@example.com`), 'request')).status, 503)
        }
        redisMode = 'success'
        for (const cap of ['0', '-1', '1.5', 'invalid', '']) {
          process.env.AUTH_MAIL_DAILY_LIMIT = cap
          assert.equal((await runtime.facade.handle(request('invalid-cap@example.com'), 'request')).status, 503)
        }
        assert.equal(calls.length, 0)
      } finally { await runtime.auth.options.database.end() }
    })
    await suite.test('provider failures and real deadline expiry are unavailable with no automatic resend', { timeout: 15000 }, async () => {
      const runtime = await fresh()
      try {
        for (const mode of ['rejected', 'missing-id', 'timeout']) {
          mailMode = mode
          const before = calls.length
          const response = await runtime.facade.handle(request(`provider-${mode}@example.com`), 'request')
          assert.equal(response.status, 503)
          assert.equal(calls.length, before + 1)
          assert.ok(!(await response.text()).includes('private provider detail'))
        }
        assert.equal(timeouts, 1)
      } finally { await runtime.auth.options.database.end() }
    })
  } finally {
    globalThis.fetch = originalFetch
    for (const key of Object.keys(process.env)) if (!(key in savedEnv)) delete process.env[key]
    Object.assign(process.env, savedEnv)
    await database.end()
    await admin.end()
  }
})
