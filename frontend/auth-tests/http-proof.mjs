import assert from 'node:assert/strict'
import { createHash, randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import test from 'node:test'

const origin = 'http://localhost:3420'
if (process.env.AUTH_PROOF_FIXTURE !== '1' || new URL(process.env.AUTH_DATABASE_URL).hostname !== 'tcw-auth042-postgres') {
  throw new Error('HTTP proof requires the isolated local auth fixture')
}

const browserHeaders = { origin, 'content-type': 'application/json', 'x-tcw-action': '1' }
const email = `http-proof-${randomUUID()}@example.com`
const foreign = 'https://redirect.invalid'
const requestPath = '/api/auth/magic-link/request'
const verifyPath = '/api/auth/magic-link/verify'
const mutations = [requestPath, verifyPath, '/api/auth/logout', '/api/chat/stream']
const redirects = [foreign, '//redirect.invalid', '/\\redirect.invalid', 'javascript:alert(1)', ' /workspace', '']

async function request(path, options = {}) {
  return fetch(new URL(path, origin), { redirect: 'manual', signal: AbortSignal.timeout(30000), ...options })
}

async function publicResponse(response, token) {
  assert.ok(response.headers.get('set-auth-jwt') === null, 'Unexpected set-auth-jwt header')
  assert.ok(response.headers.get('authorization') === null, 'Unexpected authorization header')
  assert.ok(response.headers.get('location') === null, 'Unexpected location header')
  const body = await response.text()
  assert.ok(!token || !body.includes(token), 'Response must not contain the verification credential')
  return body
}

test('Real HTTP auth boundary matrix in the isolated local fixture', async (suite) => {
  await suite.test('explicit mutation routes reject GET, HEAD, PUT, PATCH and DELETE', async () => {
    for (const path of mutations) {
      for (const method of ['GET', 'HEAD', 'PUT', 'PATCH', 'DELETE']) {
        const response = await request(path, { method })
        assert.equal(response.status, 405, `${method} ${path}`)
        assert.ok(response.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
        await response.body?.cancel()
      }
    }
    for (const path of ['/api/auth/session', '/api/auth/jwks']) {
      const response = await request(path, { method: 'POST', headers: browserHeaders, body: '{}' })
      assert.equal(response.status, 405, `POST ${path}`)
      await response.body?.cancel()
    }
  })

  await suite.test('raw library, encoded and trailing aliases never expose handlers', async () => {
    const paths = [
      '/api/auth/token', '/api/auth/get-session', '/api/auth/sign-in', '/api/auth/sign-in/magic-link',
      '/api/auth/sign-in/email', '/api/auth/sign-up/email', '/api/auth/sign-out',
      '/api/auth/magic-link/verify-token', '/api/auth/verify-email', '/api/auth/list-sessions',
      '/api/auth/revoke-session', '/api/auth/update-user', '/api/auth/.well-known/openid-configuration',
      '/api/auth/%74oken', '/api/auth/get%2dsession', '/api/auth/sign-in%2fmagic-link',
      '/api/auth/token/', '/api/auth/get-session/', '/api/auth//token',
    ]
    for (const path of paths) {
      for (const method of ['GET', 'POST']) {
        let target = path
        let response
        for (let attempt = 0; attempt < 3; attempt += 1) {
          response = await request(target, {
            method, headers: browserHeaders, ...(method === 'POST' ? { body: '{}' } : {}),
          })
          assert.ok(response.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
          if (![307, 308].includes(response.status)) break
          const location = new URL(response.headers.get('location'), origin)
          assert.equal(location.origin, origin, 'Path normalization must remain same-origin')
          target = location.pathname + location.search
          await response.body?.cancel()
        }
        assert.equal(response.status, 404, `${method} ${path}`)
        await response.body?.cancel()
      }
    }
  })

  await suite.test('mutations enforce exact Origin, action and JSON content type', async () => {
    const vectors = [
      [{ ...browserHeaders, origin: undefined }, 403],
      [{ ...browserHeaders, origin: foreign }, 403],
      [{ ...browserHeaders, origin: 'null' }, 403],
      [{ ...browserHeaders, origin: `${origin}/` }, 403],
      [{ ...browserHeaders, 'x-tcw-action': undefined }, 403],
      [{ ...browserHeaders, 'x-tcw-action': '0' }, 403],
      [{ ...browserHeaders, 'content-type': 'text/plain' }, 400],
      [{ ...browserHeaders, 'content-type': 'application/x-www-form-urlencoded' }, 400],
    ]
    for (const path of mutations) {
      for (const [headers, expected] of vectors) {
        const response = await request(path, {
          method: 'POST', headers: Object.fromEntries(Object.entries(headers).filter(([, value]) => value !== undefined)), body: '{}',
        })
        assert.equal(response.status, expected, `Guard ${path}`)
        assert.ok(response.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
        assert.equal(response.headers.get('cache-control'), 'no-store')
        await publicResponse(response)
      }
      const options = await request(path, {
        method: 'OPTIONS', headers: { origin: foreign, 'access-control-request-method': 'POST', 'access-control-request-headers': 'x-tcw-action,content-type' },
      })
      assert.equal(options.headers.get('access-control-allow-origin'), null)
      assert.equal(options.headers.get('access-control-allow-credentials'), null)
      await options.body?.cancel()
    }
  })

  await suite.test('malformed or oversized auth payloads fail without setting cookies', async () => {
    for (const body of ['{', '[]', 'null', JSON.stringify({ email, padding: 'x'.repeat(4096) })]) {
      const response = await request(requestPath, { method: 'POST', headers: browserHeaders, body })
      assert.equal(response.status, body.length > 4096 ? 413 : 400)
      assert.ok(response.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
      await publicResponse(response)
    }
  })

  await suite.test('scanner GET and HEAD do not consume a link; redirects and raw credentials stay private', async () => {
    const sent = await request(`${requestPath}?callbackURL=${encodeURIComponent(foreign)}`, {
      method: 'POST', headers: browserHeaders,
      body: JSON.stringify({ email, callbackURL: foreign, newUserCallbackURL: '//redirect.invalid', errorCallbackURL: '/\\redirect.invalid' }),
    })
    assert.equal(sent.status, 200, 'The fixture must accept one isolated test delivery')
    assert.ok(JSON.stringify(JSON.parse(await publicResponse(sent))) === JSON.stringify({ accepted: true }), 'Send response contains only acceptance')
    const file = createHash('sha256').update(email).digest('hex')
    const mail = JSON.parse(await readFile(`/evidence/outbox/${file}.json`, 'utf8'))
    assert.deepEqual(mail.to, [email])
    const linkText = mail.text.match(/http:\/\/localhost:3420\/auth\/callback#token=[a-zA-Z]{32}/)?.[0]
    assert.ok(linkText, 'Captured mail must use the canonical fragment confirmation link')
    const link = new URL(linkText)
    const token = new URLSearchParams(link.hash.slice(1)).get('token')
    assert.ok(token && /^[a-zA-Z]{32}$/.test(token), 'Captured token shape is valid')
    assert.ok(!mail.text.includes('redirect.invalid'))
    for (const method of ['GET', 'HEAD']) {
      const landing = await request(link.pathname + link.hash, { method })
      assert.equal(landing.status, 200)
      assert.ok(landing.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
      await publicResponse(landing, token)
      const scanner = await request(`${verifyPath}?token=${encodeURIComponent(token)}&callbackURL=${encodeURIComponent(foreign)}`, { method })
      assert.equal(scanner.status, 405)
      assert.ok(scanner.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
      await publicResponse(scanner, token)
    }
    for (const redirect of redirects) {
      const rejected = await request(`${verifyPath}?callbackURL=${encodeURIComponent(redirect)}`, {
        method: 'POST', headers: browserHeaders,
        body: JSON.stringify({ token: 'Z'.repeat(32), callbackURL: redirect, redirect }),
      })
      assert.equal(rejected.status, 400)
      assert.ok(rejected.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
      await publicResponse(rejected, token)
    }
    const verified = await request(`${verifyPath}?callbackURL=${encodeURIComponent(foreign)}`, {
      method: 'POST', headers: browserHeaders,
      body: JSON.stringify({ token, callbackURL: foreign, newUserCallbackURL: '//redirect.invalid', errorCallbackURL: '/\\redirect.invalid', redirect: 'javascript:alert(1)' }),
    })
    assert.equal(verified.status, 200, 'Scanner accesses must leave the link usable')
    assert.ok(JSON.stringify(JSON.parse(await publicResponse(verified, token))) === JSON.stringify({ success: true, destination: '/workspace' }), 'Verification returns only the sanitized destination')
    const cookies = verified.headers.getSetCookie()
    assert.ok(cookies.length > 0, 'Successful verification sets a session cookie')
    assert.ok(cookies.every((value) => /HttpOnly/i.test(value) && !/Domain=/i.test(value)), 'Session cookies are HttpOnly and host-only')
    const cookie = cookies.map((value) => value.split(';')[0]).join('; ')
    const session = await request('/api/auth/session', { headers: { cookie } })
    assert.equal(session.status, 200)
    assert.equal(session.headers.get('cache-control'), 'no-store')
    const sessionBody = JSON.parse(await publicResponse(session, token))
    assert.deepEqual(Object.keys(sessionBody).sort(), ['expiresAt', 'user'])
    assert.deepEqual(Object.keys(sessionBody.user).sort(), ['email', 'id'])
    assert.ok(sessionBody.user.email === email, 'Session belongs to the test identity')
    const repeated = await request(verifyPath, { method: 'POST', headers: browserHeaders, body: JSON.stringify({ token }) })
    assert.equal(repeated.status, 400)
    assert.ok(repeated.headers.get('set-cookie') === null, 'Unexpected set-cookie header')
    await publicResponse(repeated, token)
    const logout = await request('/api/auth/logout', { method: 'POST', headers: { ...browserHeaders, cookie }, body: '{}' })
    assert.equal(logout.status, 200)
    assert.ok(JSON.stringify(JSON.parse(await publicResponse(logout, token))) === JSON.stringify({ success: true }), 'Logout returns only success')
    const revoked = await request('/api/auth/session', { headers: { cookie } })
    assert.equal(revoked.status, 401)
    await publicResponse(revoked, token)
  })
})
