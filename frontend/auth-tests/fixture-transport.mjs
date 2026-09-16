import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises'
import { createHash, randomUUID } from 'node:crypto'
import { redisCommand } from './redis-fixture.mjs'

if (process.env.AUTH_PROOF_FIXTURE !== '1' || new URL(process.env.AUTH_DATABASE_URL).hostname !== 'tcw-auth042-postgres') {
  throw new Error('Transport fixtures must never load outside the isolated test environment')
}

const originalFetch = globalThis.fetch
globalThis.fetch = async (input, init = {}) => {
  const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url)
  const scenario = await readFile('/evidence/browser-scenario', 'utf8').then((value) => value.trim()).catch((error) => {
    if (error.code === 'ENOENT') return 'normal'
    throw error
  })
  if (url.hostname === 'auth-redis.invalid') {
    if (scenario === 'redis-503') return Response.json({ error: 'Fixture unavailable' }, { status: 503 })
    if (new Headers(init.headers).get('authorization') !== 'Bearer fixture-redis') return new Response('', { status: 401 })
    const command = JSON.parse(init.body)
    if (command[0] !== 'EVAL') return new Response('', { status: 400 })
    try { return Response.json({ result: await redisCommand(...command) }) }
    catch { return Response.json({ error: 'Fixture unavailable' }, { status: 503 }) }
  }
  if (url.hostname === 'api.resend.com') {
    const body = JSON.parse(init.body)
    if (new Headers(init.headers).get('authorization') !== 'Bearer fixture-resend' || !body.to.every((email) => email.endsWith('@example.com'))) {
      return new Response('', { status: 400 })
    }
    await mkdir('/evidence/outbox', { recursive: true })
    const id = createHash('sha256').update(body.to[0]).digest('hex')
    await writeFile(`/evidence/outbox/${id}.json`, JSON.stringify(body), { mode: 0o600 })
    return Response.json({ id: randomUUID() })
  }
  if (url.hostname === 'auth-backend.invalid') {
    if (url.pathname.startsWith('/internal/auth-journal')) {
      if (process.env.AUTH_JOURNAL_ENVIRONMENT !== 'test' || new Headers(init.headers).get('authorization') !== `Bearer ${process.env.AUTH_JOURNAL_TRANSPORT_SECRET}`) return new Response('', { status: 401 })
      const directory = `/evidence/journal/${createHash('sha256').update(process.env.BETTER_AUTH_URL).digest('hex')}`
      await mkdir(directory, { recursive: true })
      if (url.pathname === '/internal/auth-journal') {
        const keys = (await readdir(directory)).sort()
        return Response.json({ keys: url.searchParams.get('head') === 'true' ? keys.slice(0, 2) : keys })
      }
      const name = url.pathname.slice('/internal/auth-journal/'.length)
      if (!/^[0-9]{12}-(intent|complete)\.json$/.test(name)) return new Response('', { status: 400 })
      const path = `${directory}/${name}`
      if (init.method === 'POST') {
        try { await writeFile(path, init.body, { flag: 'wx', mode: 0o600 }) }
        catch (error) {
          if (error.code !== 'EEXIST') throw error
          if (await readFile(path, 'utf8') !== init.body) return new Response('', { status: 409 })
        }
        return new Response(null, { status: 204 })
      }
      try { return new Response(await readFile(path, 'utf8')) }
      catch (error) {
        if (error.code === 'ENOENT') return new Response('', { status: 404 })
        throw error
      }
    }
    if (scenario === 'backend-401' || scenario === 'backend-503') {
      return Response.json({ detail: 'Injected backend failure' }, { status: Number(scenario.slice(-3)) })
    }
    const encoder = new TextEncoder()
    let timer
    const stream = new ReadableStream({
      start(controller) {
        controller.enqueue(encoder.encode(`data: ${JSON.stringify({ type: 'session', session_id: randomUUID().replaceAll('-', '') })}\n\n`))
        timer = setTimeout(() => {
          controller.enqueue(encoder.encode(`data: ${JSON.stringify({ type: 'token', text: 'ローカル検証用の下書きです。' })}\n\n`))
          controller.enqueue(encoder.encode(`data: ${JSON.stringify({ type: 'done' })}\n\n`))
          controller.close()
        }, scenario === 'slow' ? 15000 : 800)
      },
      cancel() { clearTimeout(timer) },
    })
    return new Response(stream, { headers: { 'Content-Type': 'text/event-stream' } })
  }
  return originalFetch(input, init)
}
