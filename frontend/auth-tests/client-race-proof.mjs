import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'
import vm from 'node:vm'
import ts from 'typescript'

const hookSource = await readFile(new URL('../hooks/useChatStream.ts', import.meta.url), 'utf8')
const sseSource = await readFile(new URL('../lib/sse.ts', import.meta.url), 'utf8')

function compile(source, imports, globals = {}) {
  const exports = {}
  const code = ts.transpileModule(source, {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
  }).outputText
  vm.runInNewContext(code, {
    exports,
    require(name) {
      assert.ok(Object.hasOwn(imports, name), `Unexpected import: ${name}`)
      return imports[name]
    },
    AbortController, TextDecoder, performance, ...globals,
  })
  return exports
}

const sse = compile(sseSource, {})

function deferred() {
  let resolve
  let reject
  const promise = new Promise((done, fail) => { resolve = done; reject = fail })
  return { promise, resolve, reject }
}

function transport() {
  let writer
  let readCount = 0
  const body = new ReadableStream({
    start(controller) { writer = controller },
    pull() { readCount += 1 },
  })
  return {
    response: new Response(body),
    emit(event) { writer.enqueue(new TextEncoder().encode(`data: ${JSON.stringify(event)}\n\n`)) },
    close() { writer.close() },
    reads: () => readCount,
  }
}

function mount(chat, { removeGuards = false } = {}) {
  const slots = []
  const effects = []
  const intervals = new Map()
  const timeouts = new Map()
  let cursor = 0
  let timerId = 0
  let writes = 0
  let current
  let authenticated = true
  const same = (left, right) => left && right && left.length === right.length && left.every((value, index) => Object.is(value, right[index]))
  const react = {
    useState(initial) {
      const index = cursor++
      if (!slots[index]) slots[index] = { value: initial }
      return [slots[index].value, (value) => {
        slots[index].value = typeof value === 'function' ? value(slots[index].value) : value
        writes += 1
      }]
    },
    useRef(value) {
      const index = cursor++
      if (!slots[index]) slots[index] = { current: value }
      return slots[index]
    },
    useCallback(callback, dependencies) {
      const index = cursor++
      if (!same(slots[index]?.dependencies, dependencies)) slots[index] = { callback, dependencies }
      return slots[index].callback
    },
    useEffect(callback, dependencies) {
      const index = cursor++
      if (!same(slots[index]?.dependencies, dependencies)) {
        const previous = slots[index]
        effects.push(() => {
          previous?.cleanup?.()
          slots[index] = { dependencies, cleanup: callback() }
        })
      }
    },
  }
  const source = removeGuards
    ? hookSource.replaceAll('if (epoch !== requestEpoch.current || controller.signal.aborted)', 'if (false)')
    : hookSource
  if (removeGuards) assert.notEqual(source, hookSource)
  const hookExports = compile(source, { react, '@/lib/api': { chat }, '@/lib/sse': sse }, {
    window: {
      setTimeout(callback) { const id = ++timerId; timeouts.set(id, callback); return id },
      clearTimeout(id) { timeouts.delete(id) },
    },
    setInterval(callback) { const id = ++timerId; intervals.set(id, callback); return id },
    clearInterval(id) { intervals.delete(id) },
  })
  const render = () => {
    cursor = 0
    current = Reflect.apply(hookExports.useChatStream, undefined, ['frozen-owner-a', authenticated])
    while (effects.length) effects.shift()()
    return current
  }
  render()
  return {
    render,
    send: (...args) => current.send(...args),
    loseAuth() { authenticated = false; render(); this.flushTimeouts(); return render() },
    resumeAuth() { authenticated = true; return render() },
    flushTimeouts() {
      const pending = [...timeouts.values()]
      timeouts.clear()
      for (const callback of pending) callback()
    },
    tick(count = 100) {
      for (let step = 0; step < count; step += 1) for (const callback of [...intervals.values()]) callback()
      return render()
    },
    unmount() { for (const slot of slots) slot?.cleanup?.() },
    writes: () => writes,
  }
}

function snapshot(state) {
  return JSON.parse(JSON.stringify(state))
}

async function settle() {
  await new Promise((resolve) => setImmediate(resolve))
}

test('late response headers cannot clear an existing draft after auth loss', async () => {
  const initial = transport()
  const pending = deferred()
  let calls = 0
  let signal
  const hook = mount(async (_, options) => {
    signal = options.signal
    calls += 1
    return calls === 1 ? initial.response : pending.promise
  })
  const first = hook.send({ message: 'seed', mode: 'draft' })
  initial.emit({ type: 'token', text: '# Original draft' })
  initial.emit({ type: 'done' })
  initial.close()
  await first
  assert.equal(hook.tick().draftOutput, '# Original draft')
  const second = hook.send({ message: 'replacement', mode: 'draft' })
  const before = snapshot(hook.loseAuth())
  assert.equal(signal.aborted, true)
  pending.resolve(new Response('data: {"type":"token","text":"STALE"}\n\n'))
  await second
  assert.deepEqual(snapshot(hook.tick()), before)
  hook.unmount()
})

test('delivered post-cancellation SSE events cannot mutate client state', async () => {
  for (const event of [
    { type: 'source', title: 'stale', url: 'https://example.com/stale' },
    { type: 'error', message: 'stale error' },
    { type: 'brief_suggestions', suggestions: { stale: true } },
    { type: 'phase', agent: 'stale', state: 'done' },
  ]) {
    const stream = transport()
    let signal
    const hook = mount(async (_, options) => { signal = options.signal; return stream.response })
    const work = hook.send({ message: 'test', mode: 'draft' })
    await settle()
    assert.ok(stream.reads() > 0)
    const before = snapshot(hook.loseAuth())
    assert.equal(signal.aborted, true)
    stream.emit(event)
    stream.close()
    await work
    assert.deepEqual(snapshot(hook.tick()), before, event.type)
    hook.unmount()
  }
})

test('a late transport rejection does not replace auth-loss recovery state', async () => {
  const pending = deferred()
  const hook = mount(() => pending.promise)
  const work = hook.send({ message: 'test', mode: 'draft' })
  const before = snapshot(hook.loseAuth())
  pending.reject(new Error('late transport failure'))
  await work
  assert.deepEqual(snapshot(hook.tick()), before)
  hook.unmount()
})

test('auth loss prevents queued tokens from reaching the next animation flush', async () => {
  const stream = transport()
  const hook = mount(async () => stream.response)
  const work = hook.send({ message: 'test', mode: 'draft' })
  stream.emit({ type: 'token', text: 'QUEUED' })
  await settle()
  const before = snapshot(hook.loseAuth())
  stream.close()
  await work
  assert.equal(before.draftOutput, '')
  assert.deepEqual(snapshot(hook.tick()), before)
  hook.unmount()
})

async function deliverOldTokenDuringFreshRequest(removeGuards) {
  const oldStream = transport()
  const freshStream = transport()
  let calls = 0
  const hook = mount(async () => ++calls === 1 ? oldStream.response : freshStream.response, { removeGuards })
  const obsolete = hook.send({ message: 'old', mode: 'draft' })
  await settle()
  hook.loseAuth()
  hook.resumeAuth()
  const fresh = hook.send({ message: 'fresh', mode: 'draft' })
  await settle()
  assert.equal(hook.render().isStreaming, true)
  oldStream.emit({ type: 'token', text: 'STALE' })
  oldStream.close()
  await obsolete
  freshStream.emit({ type: 'token', text: 'Fresh' })
  freshStream.emit({ type: 'done' })
  freshStream.close()
  await fresh
  const output = hook.tick().draftOutput
  hook.unmount()
  return output
}

test('a delivered obsolete token cannot contaminate the next active stream', async () => {
  assert.equal(await deliverOldTokenDuringFreshRequest(false), 'Fresh')
})

test('token negative control exposes contamination when response guards are removed', async () => {
  assert.equal(await deliverOldTokenDuringFreshRequest(true), 'STALEFresh')
})

test('an obsolete request cannot end or contaminate a fresh request after relogin', async () => {
  const pending = deferred()
  const freshStream = transport()
  let calls = 0
  const hook = mount(() => ++calls === 1 ? pending.promise : Promise.resolve(freshStream.response))
  const obsolete = hook.send({ message: 'old', mode: 'draft' })
  hook.loseAuth()
  hook.resumeAuth()
  const fresh = hook.send({ message: 'fresh', mode: 'draft' })
  await settle()
  assert.equal(hook.render().isStreaming, true)
  const before = snapshot(hook.render())
  pending.reject(new Error('obsolete request failure'))
  await obsolete
  assert.deepEqual(snapshot(hook.render()), before)
  freshStream.emit({ type: 'token', text: 'Fresh response' })
  freshStream.emit({ type: 'done' })
  freshStream.close()
  await fresh
  const after = hook.tick()
  assert.equal(after.draftOutput, 'Fresh response')
  assert.equal(after.isStreaming, false)
  assert.equal(after.error, null)
  hook.unmount()
})

test('unmounted hook ignores delivered events without further state writes', async () => {
  const stream = transport()
  const hook = mount(async () => stream.response)
  const work = hook.send({ message: 'test', mode: 'draft' })
  await settle()
  hook.unmount()
  const before = hook.writes()
  stream.emit({ type: 'error', message: 'late error after unmount' })
  stream.close()
  await work
  assert.equal(hook.writes(), before)
})

test('negative control detects a delivered stale event when response guards are removed', async () => {
  const stream = transport()
  const hook = mount(async () => stream.response, { removeGuards: true })
  const work = hook.send({ message: 'test', mode: 'draft' })
  await settle()
  const before = snapshot(hook.loseAuth())
  stream.emit({ type: 'error', message: 'unguarded stale event' })
  stream.close()
  await work
  const after = snapshot(hook.render())
  assert.notDeepEqual(after, before)
  assert.equal(after.error, 'unguarded stale event')
  hook.unmount()
})
