import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import test from 'node:test'
import { admissionScript, trustedClientIp } from '../lib/server/auth-runtime.ts'
import { redisCommand } from './redis-fixture.mjs'

test('atomic admission has no cross-connection overshoot', async () => {
  const key = `proof:${randomUUID()}`
  const results = await Promise.all(Array.from({ length: 40 }, () => redisCommand('EVAL', admissionScript, 1, key, 5, 60)))
  assert.equal(results.filter((result) => result === 1).length, 5)
  assert.equal(await redisCommand('GET', key), '5')
  assert.ok(await redisCommand('TTL', key) > 0)
})

test('email cooldown failure does not charge other admission counters', async () => {
  const prefix = `proof:${randomUUID()}`
  const command = ['EVAL', admissionScript, 3, `${prefix}:cooldown`, `${prefix}:email`, `${prefix}:global`, 1, 60, 5, 3600, 200, 86400]
  assert.equal(await redisCommand(...command), 1)
  assert.equal(await redisCommand(...command), 0)
  assert.equal(await redisCommand('GET', `${prefix}:global`), '1')
})

test('untrusted forwarded headers cannot split local IP limits', () => {
  const previous = process.env.VERCEL
  try {
    delete process.env.VERCEL
    assert.equal(trustedClientIp(new Request('http://localhost', { headers: { 'x-forwarded-for': '1.2.3.4' } })), 'unresolved')
    process.env.VERCEL = '1'
    assert.equal(trustedClientIp(new Request('http://localhost', { headers: { 'x-real-ip': '1.2.3.4' } })), 'unresolved')
    assert.equal(trustedClientIp(new Request('http://localhost', { headers: { 'x-forwarded-for': '1.2.3.4, 5.6.7.8' } })), 'unresolved')
    assert.equal(trustedClientIp(new Request('http://localhost', { headers: { 'x-forwarded-for': '1.2.3.4' } })), '1.2.3.4')
  } finally {
    if (previous === undefined) delete process.env.VERCEL
    else process.env.VERCEL = previous
  }
})
