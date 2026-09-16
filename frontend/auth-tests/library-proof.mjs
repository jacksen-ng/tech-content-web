import assert from 'node:assert/strict'
import { randomUUID, createPublicKey, verify } from 'node:crypto'
import { writeFile, mkdir } from 'node:fs/promises'
import { spawn } from 'node:child_process'
import test from 'node:test'
import { Pool } from 'pg'
import { getMigrations } from 'better-auth/db/migration'
import { createAppAuth } from '../lib/server/auth-config.ts'
import { AuthHttpError, authFailure, authJson, createAuthFacade } from '../lib/server/auth-http.ts'
import { bridgeChat } from '../lib/server/auth-chat.ts'

const databaseURL = process.env.AUTH_TEST_DATABASE_URL
if (!databaseURL || new URL(databaseURL).hostname !== 'tcw-auth042-postgres') {
  throw new Error('Library proof only runs against the isolated auth test container')
}

test('Better Auth PostgreSQL lifecycle and server API proof', async (suite) => {
  const admin = new Pool({ connectionString: databaseURL, max: 1 })
  const databaseName = `proof_${randomUUID().replaceAll('-', '')}`
  await admin.query(`CREATE DATABASE "${databaseName}"`)
  const url = new URL(databaseURL)
  url.pathname = `/${databaseName}`
  const database = new Pool({ connectionString: url.toString(), max: 4 })
  const deliveries = []
  const origin = 'https://auth-proof.example'
  const headers = new Headers({ origin, 'content-type': 'application/json' })
  const auth = createAppAuth({
    database,
    origin,
    audience: 'tech-content-backend-test',
    secret: randomUUID() + randomUUID(),
    sendMagicLink: async (delivery) => { deliveries.push(delivery) },
  })
  let paused = false
  let unavailable = false
  let admitted = 0
  const facade = createAuthFacade({
    auth, database, origin,
    admissionsPaused: () => paused,
    admit: async () => {
      if (unavailable) throw new Error('Injected limiter outage')
      admitted += 1
    },
  })
  const browserRequest = (path, body = {}, extras = {}) => new Request(`${origin}${path}`, {
    method: 'POST',
    headers: { origin, 'content-type': 'application/json', 'x-tcw-action': '1', ...extras },
    body: JSON.stringify(body),
  })
  const email = 'imported@example.com'
  const id = randomUUID()
  let cookie
  let consumedToken

  const requestLink = async (address = email) => {
    await auth.api.signInMagicLink({ body: { email: address }, headers })
    return deliveries.at(-1).token
  }
  const redeem = (token) => auth.api.magicLinkVerify({
    query: { token }, headers, asResponse: true,
  })

  try {
    await suite.test('generate and apply the pinned library schema', async () => {
      const migration = await getMigrations(auth.options)
      assert.deepEqual(migration.unsafeChanges, [])
      assert.deepEqual(migration.schemaProblems, [])
      const sql = await migration.compileMigrations()
      await mkdir('/evidence', { recursive: true })
      await writeFile('/evidence/001-better-auth.sql', sql)
      await migration.runMigrations()
      const again = await getMigrations(auth.options)
      assert.equal(again.toBeCreated.length, 0)
      assert.equal(again.toBeAdded.length, 0)
      assert.equal(again.toBeAddedIndexes.length, 0)
    })

    await suite.test('preserve imported UUID and hash emailed verification token', async () => {
      await database.query(
        'INSERT INTO "user" (id, name, email, "emailVerified", "createdAt", "updatedAt", "accountStatus") VALUES ($1, $2, $3, false, now(), now(), $4)',
        [id, '', email, 'active'],
      )
      consumedToken = await requestLink()
      const values = await database.query('SELECT identifier, value, "expiresAt" FROM verification')
      assert.equal(values.rows.length, 1)
      assert.notEqual(values.rows[0].identifier, consumedToken)
      assert.ok(!JSON.stringify(values.rows[0]).includes(consumedToken))
      assert.ok(new Date(values.rows[0].expiresAt).getTime() - Date.now() > 14 * 60 * 1000)
    })

    await suite.test('server verification provides Cookie and keeps the imported UUID', async () => {
      const response = await redeem(consumedToken)
      assert.equal(response.status, 200)
      const cookies = response.headers.getSetCookie()
      assert.ok(cookies.some((value) => /HttpOnly/i.test(value) && /Secure/i.test(value)))
      assert.ok(cookies.every((value) => !/Domain=/i.test(value)))
      cookie = cookies.map((value) => value.split(';')[0]).join('; ')
      const data = await response.json()
      assert.equal(data.user.id, id)
      assert.equal(data.user.emailVerified, true)
      assert.equal(response.headers.get('set-auth-jwt'), null)
      assert.ok(data.token, 'Raw library output contains a token; the facade must scrub it')
    })

    await suite.test('fixed seven-day database session survives a fresh auth instance', async () => {
      const sessions = await database.query('SELECT "expiresAt", "createdAt", "updatedAt" FROM session')
      const entry = sessions.rows[0]
      assert.ok(Math.abs(new Date(entry.expiresAt) - new Date(entry.createdAt) - 604800000) < 2000)
      const fresh = createAppAuth({ ...auth.options, database, origin, audience: 'tech-content-backend-test', secret: auth.options.secret, sendMagicLink: async () => {} })
      const session = await fresh.api.getSession({ headers: new Headers({ cookie }), query: { disableCookieCache: true } })
      assert.equal(session.user.id, id)
      const after = await database.query('SELECT "expiresAt", "updatedAt" FROM session')
      assert.equal(after.rows[0].expiresAt.toISOString(), entry.expiresAt.toISOString())
      assert.equal(after.rows[0].updatedAt.toISOString(), entry.updatedAt.toISOString())
    })

    await suite.test('used and incorrect links never mint additional sessions', async () => {
      assert.notEqual((await redeem(consumedToken)).status, 200)
      assert.notEqual((await redeem('incorrect-token')).status, 200)
      assert.equal((await database.query('SELECT count(*)::int AS n FROM session')).rows[0].n, 1)
    })

    await suite.test('concurrent verification consumes a link at most once', async () => {
      const token = await requestLink()
      const responses = await Promise.all(Array.from({ length: 8 }, () => redeem(token)))
      assert.equal(responses.filter((response) => response.status === 200).length, 1)
    })

    await suite.test('separate processes consume one link exactly once', { timeout: 20000 }, async () => {
      const token = await requestLink()
      const before = (await database.query('SELECT count(*)::int AS n FROM session')).rows[0].n
      const statuses = await Promise.all(Array.from({ length: 4 }, () => new Promise((resolve, reject) => {
        const child = spawn(process.execPath, ['--experimental-strip-types', 'auth-tests/verify-worker.mjs'], { stdio: ['pipe', 'pipe', 'pipe'] })
        let output = ''
        child.stdout.on('data', (chunk) => { output += chunk })
        child.stderr.resume()
        child.on('error', reject)
        child.on('close', (code) => code === 0 ? resolve(Number(output)) : reject(new Error('Isolated verify worker failed')))
        child.stdin.end(JSON.stringify({ connection: url.toString(), origin, audience: 'tech-content-backend-test', secret: auth.options.secret, token }))
      })))
      assert.equal(statuses.filter((status) => status === 200).length, 1)
      assert.equal((await database.query('SELECT count(*)::int AS n FROM session')).rows[0].n, before + 1)
    })

    await suite.test('independently issued sibling links each remain single-use', async () => {
      const first = await requestLink()
      const second = await requestLink()
      assert.notEqual(first, second)
      assert.equal((await redeem(first)).status, 200)
      assert.equal((await redeem(second)).status, 200)
      assert.notEqual((await redeem(first)).status, 200)
      assert.notEqual((await redeem(second)).status, 200)
    })

    await suite.test('expired links cannot establish sessions', async () => {
      const token = await requestLink()
      await database.query('UPDATE verification SET "expiresAt" = now() - interval \'1 minute\'')
      assert.notEqual((await redeem(token)).status, 200)
    })

    await suite.test('ES256 JWT contains only approved claims and verifies against JWKS', async () => {
      const result = await auth.api.getToken({ headers: new Headers({ cookie }) })
      const [encodedHeader, encodedPayload, signature] = result.token.split('.')
      const header = JSON.parse(Buffer.from(encodedHeader, 'base64url'))
      const claims = JSON.parse(Buffer.from(encodedPayload, 'base64url'))
      assert.equal(header.alg, 'ES256')
      assert.equal(claims.sub, id)
      assert.equal(claims.iss, origin)
      assert.equal(claims.aud, 'tech-content-backend-test')
      assert.ok(claims.exp - claims.iat <= 60)
      assert.deepEqual(Object.keys(claims).sort(), ['aud', 'exp', 'iat', 'iss', 'sub'])
      const jwks = await auth.api.getJwks()
      assert.ok(jwks.keys.every((key) => !key.d))
      const key = jwks.keys.find((entry) => entry.kid === header.kid)
      assert.ok(verify('sha256', Buffer.from(`${encodedHeader}.${encodedPayload}`), { key: createPublicKey({ key, format: 'jwk' }), dsaEncoding: 'ieee-p1363' }, Buffer.from(signature, 'base64url')))
    })

    await suite.test('disabled users cannot receive a new session after token consumption', async () => {
      const token = await requestLink()
      const before = (await database.query('SELECT count(*)::int AS n FROM session')).rows[0].n
      await database.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['disabled', id])
      assert.equal((await redeem(token)).status, 403)
      assert.equal((await database.query('SELECT count(*)::int AS n FROM session')).rows[0].n, before)
      await database.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['active', id])
      assert.notEqual((await redeem(token)).status, 200)
      assert.equal((await redeem(await requestLink())).status, 200)
    })

    await suite.test('logout revokes the persistent session', async () => {
      await auth.api.signOut({ headers: new Headers({ cookie, origin }) })
      assert.equal(await auth.api.getSession({ headers: new Headers({ cookie }), query: { disableCookieCache: true } }), null)
    })

    await suite.test('facade rejects scanner methods and cross-origin submissions before admission', async () => {
      const before = admitted
      for (const method of ['GET', 'HEAD']) {
        const response = await facade.handle(new Request(`${origin}/api/auth/magic-link/verify`, { method }), 'verify')
        assert.equal(response.status, 405)
      }
      for (const extra of [{ origin: 'https://foreign.example' }, { origin: '' }, { 'x-tcw-action': '' }, { 'content-type': 'text/plain' }]) {
        const response = await facade.handle(browserRequest('/api/auth/magic-link/request', { email }, extra), 'request')
        assert.ok([400, 403].includes(response.status))
      }
      assert.equal(admitted, before)
    })

    await suite.test('facade sanitizes verification and session while rejecting client redirects', async () => {
      const sent = await facade.handle(browserRequest('/api/auth/magic-link/request', { email, callbackURL: 'https://foreign.example' }), 'request')
      assert.equal(sent.status, 200)
      const token = deliveries.at(-1).token
      const response = await facade.handle(browserRequest('/api/auth/magic-link/verify', { token, callbackURL: '//foreign.example' }), 'verify')
      assert.equal(response.status, 200)
      assert.deepEqual(await response.json(), { success: true, destination: '/workspace' })
      assert.equal(response.headers.get('set-auth-jwt'), null)
      assert.equal(response.headers.get('cache-control'), 'no-store')
      const newCookie = response.headers.getSetCookie().map((value) => value.split(';')[0]).join('; ')
      cookie = newCookie
      const state = await facade.handle(new Request(`${origin}/api/auth/session`, { headers: { cookie: newCookie } }), 'session')
      const body = await state.json()
      assert.deepEqual(Object.keys(body).sort(), ['expiresAt', 'user'])
      assert.deepEqual(Object.keys(body.user).sort(), ['email', 'id'])
      assert.equal(body.user.id, id)
      await database.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['disabled', id])
      assert.equal((await facade.handle(new Request(`${origin}/api/auth/session`, { headers: { cookie: newCookie } }), 'session')).status, 401)
      await database.query('UPDATE "user" SET "accountStatus" = $1 WHERE id = $2', ['active', id])
      const anonymous = await facade.handle(new Request(`${origin}/api/auth/session`), 'session')
      assert.equal(anonymous.status, 401)
      const signedOut = await facade.handle(browserRequest('/api/auth/logout', {}, { cookie: newCookie }), 'logout')
      assert.equal(signedOut.status, 200)
      assert.ok(signedOut.headers.getSetCookie().some((value) => /Max-Age=0/i.test(value)))
    })

    await suite.test('bridge reconstructs private headers and streams before upstream completion', { timeout: 3000 }, async () => {
      const signedIn = await redeem(await requestLink())
      cookie = signedIn.headers.getSetCookie().map((value) => value.split(';')[0]).join('; ')
      let upstreamController
      let cancelled = false
      const stream = new ReadableStream({
        start(controller) { upstreamController = controller; controller.enqueue(new TextEncoder().encode('data: first\n\n')) },
        cancel() { cancelled = true },
      })
      let forwarded
      const runtime = { auth, facade, origin, admissionsPaused: () => false }
      const request = browserRequest('/api/chat/stream', { message: 'test' }, {
        cookie, 'x-tcw-session-user': id, authorization: 'Bearer forged', 'x-auth-bridge': 'forged', 'x-user-id': 'forged',
      })
      const response = await bridgeChat(request, runtime, 'https://backend.example', 'internal-bridge-credential-with-over-32-characters', async (url, init) => {
        assert.equal(url.toString(), 'https://backend.example/chat/stream')
        forwarded = new Headers(init.headers)
        assert.equal(forwarded.get('x-user-id'), null)
        assert.equal(forwarded.get('cookie'), null)
        assert.equal(forwarded.get('x-auth-bridge'), 'internal-bridge-credential-with-over-32-characters')
        assert.notEqual(forwarded.get('authorization'), 'Bearer forged')
        assert.equal(JSON.parse(init.body).message, 'test')
        return new Response(stream, { headers: { 'content-type': 'text/event-stream', 'set-auth-jwt': 'must-not-leak' } })
      })
      assert.equal(response.status, 200)
      assert.equal(response.headers.get('set-auth-jwt'), null)
      assert.equal(response.headers.get('authorization'), null)
      const reader = response.body.getReader()
      assert.equal(new TextDecoder().decode((await reader.read()).value), 'data: first\n\n')
      upstreamController.enqueue(new TextEncoder().encode('data: second\n\n'))
      assert.equal(new TextDecoder().decode((await reader.read()).value), 'data: second\n\n')
      await reader.cancel()
      assert.equal(cancelled, true)
    })

    await suite.test('bridge rejects changed account, logout and maintenance before forwarding', async () => {
      const runtime = { auth, facade, origin, admissionsPaused: () => false }
      let calls = 0
      const upstream = async () => { calls += 1; return new Response('unexpected') }
      const call = (headers) => bridgeChat(browserRequest('/api/chat/stream', { message: 'test' }, headers), runtime, 'https://backend.example', 'internal-bridge-credential-with-over-32-characters', upstream)
      assert.equal((await call({ cookie, 'x-tcw-session-user': 'another-user' })).status, 409)
      assert.equal((await call({ 'x-tcw-session-user': id })).status, 401)
      runtime.admissionsPaused = () => true
      assert.equal((await call({ cookie, 'x-tcw-session-user': id })).status, 503)
      assert.equal(calls, 0)
    })

    await suite.test('bridge sanitizes upstream failures without retrying or forwarding credential headers', async () => {
      const authLimited = authFailure(new AuthHttpError(429))
      assert.equal(authLimited.headers.get('retry-after'), '60')
      assert.deepEqual(await authLimited.json(), { detail: 'しばらく待ってから、もう一度お試しください。' })
      const runtime = { auth, facade, origin, admissionsPaused: () => false }
      for (const status of [302, 401, 403, 404, 429, 500, 503]) {
        let calls = 0
        let cancelled = false
        const request = browserRequest('/api/chat/stream', { message: 'test' }, { cookie, 'x-tcw-session-user': id })
        const response = await bridgeChat(request, runtime, 'https://backend.example', 'internal-bridge-credential-with-over-32-characters', async () => {
          calls += 1
          return new Response(new ReadableStream({ cancel() { cancelled = true } }), { status, headers: { 'set-cookie': 'private=upstream', location: 'https://foreign.example', 'set-auth-jwt': 'private-jwt' } })
        })
        assert.equal(response.status, [401, 403, 404, 429].includes(status) ? status : 503)
        assert.equal(calls, 1)
        assert.equal(cancelled, true)
        assert.equal(response.headers.get('set-cookie'), null)
        assert.equal(response.headers.get('location'), null)
        assert.equal(response.headers.get('set-auth-jwt'), null)
        assert.equal(response.headers.get('cache-control'), 'no-store')
        const responseBody = await response.json()
        assert.ok(!JSON.stringify(responseBody).includes('private'))
        if (status === 429) {
          assert.deepEqual(responseBody, { detail: '本日の利用上限に達しました。明日またお試しください。' })
          assert.equal(response.headers.get('retry-after'), null)
        }
      }
    })

    await suite.test('bridge timeout and browser abort propagate without automatic retry', { timeout: 3000 }, async () => {
      const runtime = { auth, facade, origin, admissionsPaused: () => false }
      const base = () => browserRequest('/api/chat/stream', { message: 'test' }, { cookie, 'x-tcw-session-user': id })
      let calls = 0
      const response = await bridgeChat(base(), runtime, 'https://backend.example', 'internal-bridge-credential-with-over-32-characters', async () => {
        calls += 1
        throw new DOMException('Injected timeout', 'TimeoutError')
      })
      assert.equal(response.status, 503)
      assert.equal(calls, 1)
      const controller = new AbortController()
      let observedAbort = false
      const pending = bridgeChat(new Request(base(), { signal: controller.signal }), runtime, 'https://backend.example', 'internal-bridge-credential-with-over-32-characters', async (_url, init) => {
        controller.abort()
        observedAbort = init.signal.aborted
        throw init.signal.reason
      })
      assert.equal((await pending).status, 503)
      assert.equal(observedAbort, true)
    })

    await suite.test('alternating users cannot reuse cached identity and expired sessions fail closed', async () => {
      const other = await redeem(await requestLink('alternate@example.com'))
      const otherId = (await other.json()).user.id
      const otherCookie = other.headers.getSetCookie().map((value) => value.split(';')[0]).join('; ')
      for (const [expectedId, currentCookie] of [[id, cookie], [otherId, otherCookie], [id, cookie], [otherId, otherCookie]]) {
        const response = await facade.handle(new Request(`${origin}/api/auth/session`, { headers: { cookie: currentCookie } }), 'session')
        assert.equal(response.status, 200)
        assert.equal(response.headers.get('cache-control'), 'no-store')
        assert.equal(response.headers.get('set-auth-jwt'), null)
        assert.deepEqual(response.headers.getSetCookie(), [])
        const body = await response.json()
        assert.equal(body.user.id, expectedId)
        assert.deepEqual(Object.keys(body).sort(), ['expiresAt', 'user'])
      }
      for (const [address, expectedId] of [[email, id], ['alternate@example.com', otherId], [email, id], ['alternate@example.com', otherId]]) {
        const token = await requestLink(address)
        const verification = await facade.handle(browserRequest('/api/auth/magic-link/verify', { token }), 'verify')
        assert.equal(verification.status, 200)
        assert.deepEqual(await verification.json(), { success: true, destination: '/workspace' })
        const currentCookie = verification.headers.getSetCookie().map((value) => value.split(';')[0]).join('; ')
        const session = await facade.handle(new Request(`${origin}/api/auth/session`, { headers: { cookie: currentCookie } }), 'session')
        assert.equal(session.headers.get('cache-control'), 'no-store')
        assert.equal((await session.json()).user.id, expectedId)
      }
      await database.query('UPDATE session SET "expiresAt" = now() - interval \'1 second\' WHERE "userId" = $1', [otherId])
      const expired = await facade.handle(new Request(`${origin}/api/auth/session`, { headers: { cookie: otherCookie } }), 'session')
      assert.equal(expired.status, 401)
      const response = authJson({ success: true }, 200, new Headers([['set-cookie', 'one=fixture; HttpOnly'], ['set-cookie', 'two=fixture; HttpOnly']]))
      assert.deepEqual(response.headers.getSetCookie(), ['one=fixture; HttpOnly', 'two=fixture; HttpOnly'])
    })

    await suite.test('maintenance and limiter outage fail closed without sending mail', async () => {
      const before = deliveries.length
      paused = true
      assert.equal((await facade.handle(browserRequest('/api/auth/magic-link/request', { email }), 'request')).status, 503)
      paused = false
      unavailable = true
      assert.equal((await facade.handle(browserRequest('/api/auth/magic-link/request', { email }), 'request')).status, 503)
      unavailable = false
      assert.equal(deliveries.length, before)
    })

    await suite.test('open signup creates an independently verified UUID identity', async () => {
      const response = await redeem(await requestLink('new-user@example.com'))
      assert.equal(response.status, 200)
      const data = await response.json()
      assert.notEqual(data.user.id, id)
      assert.match(data.user.id, /^[0-9a-f-]{36}$/)
      assert.equal(data.user.emailVerified, true)
    })

    await suite.test('logout cannot falsely succeed when persistent deletion fails', async () => {
      const response = await redeem(await requestLink())
      const currentCookie = response.headers.getSetCookie().map((value) => value.split(';')[0]).join('; ')
      cookie = currentCookie
      await database.query("CREATE FUNCTION proof_refuse_delete() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Injected deletion failure'; END $$")
      await database.query('CREATE TRIGGER proof_refuse_delete BEFORE DELETE ON session FOR EACH ROW EXECUTE FUNCTION proof_refuse_delete()')
      const logout = await facade.handle(browserRequest('/api/auth/logout', {}, { cookie: currentCookie }), 'logout')
      assert.equal(logout.status, 503)
      assert.deepEqual(logout.headers.getSetCookie(), [])
      const state = await facade.handle(new Request(`${origin}/api/auth/session`, { headers: { cookie: currentCookie } }), 'session')
      assert.equal(state.status, 200)
    })

    await suite.test('logout storage read failure is unavailable and does not clear the Cookie', async () => {
      await database.query('ALTER TABLE session RENAME TO session_unavailable')
      const response = await facade.handle(browserRequest('/api/auth/logout', {}, { cookie }), 'logout')
      assert.equal(response.status, 503)
      assert.deepEqual(response.headers.getSetCookie(), [])
    })
  } finally {
    await database.end()
    await admin.end()
  }
})
