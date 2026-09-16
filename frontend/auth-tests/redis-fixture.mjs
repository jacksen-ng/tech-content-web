import { createConnection } from 'node:net'

function parse(buffer, offset = 0) {
  const end = buffer.indexOf('\r\n', offset)
  if (end < 0) return null
  const kind = String.fromCharCode(buffer[offset])
  const line = buffer.subarray(offset + 1, end).toString()
  let next = end + 2
  if (kind === '-') throw new Error('Redis fixture command failed')
  if (kind === '+') return [line, next]
  if (kind === ':') return [Number(line), next]
  if (kind === '$') {
    const length = Number(line)
    if (length === -1) return [null, next]
    if (buffer.length < next + length + 2) return null
    return [buffer.subarray(next, next + length).toString(), next + length + 2]
  }
  if (kind === '*') {
    const values = []
    for (let index = 0; index < Number(line); index += 1) {
      const result = parse(buffer, next)
      if (!result) return null
      values.push(result[0])
      next = result[1]
    }
    return [values, next]
  }
  throw new Error('Invalid Redis fixture response')
}

export function redisCommand(...parts) {
  if (process.env.AUTH_TEST_REDIS_HOST !== 'tcw-auth042-redis') throw new Error('Isolated Redis fixture is required')
  return new Promise((resolve, reject) => {
    const socket = createConnection({ host: 'tcw-auth042-redis', port: 6379 })
    let received = Buffer.alloc(0)
    socket.setTimeout(3000, () => socket.destroy(new Error('Redis fixture timeout')))
    socket.on('error', reject)
    socket.on('connect', () => {
      const data = [Buffer.from(`*${parts.length}\r\n`)]
      for (const part of parts) {
        const value = Buffer.from(String(part))
        data.push(Buffer.from(`$${value.length}\r\n`), value, Buffer.from('\r\n'))
      }
      socket.write(Buffer.concat(data))
    })
    socket.on('data', (chunk) => {
      received = Buffer.concat([received, chunk])
      try {
        const result = parse(received)
        if (result) { socket.end(); resolve(result[0]) }
      } catch (error) { socket.destroy(); reject(error) }
    })
  })
}
