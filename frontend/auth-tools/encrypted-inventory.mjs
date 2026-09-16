import { createCipheriv, createDecipheriv, randomBytes } from 'node:crypto'
import { readFile, writeFile } from 'node:fs/promises'

function encryptionKey(value) {
  const key = Buffer.from(value ?? '', 'base64')
  if (key.length !== 32) throw new Error('A 32-byte inventory encryption key is required')
  return key
}

export function encryptInventory(inventory, encodedKey) {
  const iv = randomBytes(12)
  const cipher = createCipheriv('aes-256-gcm', encryptionKey(encodedKey), iv)
  const plaintext = Buffer.from(JSON.stringify(inventory))
  try {
    const ciphertext = Buffer.concat([cipher.update(plaintext), cipher.final()])
    return JSON.stringify({ version: 1, iv: iv.toString('base64'), tag: cipher.getAuthTag().toString('base64'), ciphertext: ciphertext.toString('base64') })
  } finally {
    plaintext.fill(0)
  }
}

export function decryptInventory(encoded, encodedKey) {
  const envelope = JSON.parse(encoded)
  if (envelope.version !== 1) throw new Error('Invalid inventory envelope')
  const iv = Buffer.from(envelope.iv, 'base64')
  const tag = Buffer.from(envelope.tag, 'base64')
  if (iv.length !== 12 || tag.length !== 16) throw new Error('Invalid inventory encryption parameters')
  const decipher = createDecipheriv('aes-256-gcm', encryptionKey(encodedKey), iv)
  decipher.setAuthTag(tag)
  const plaintext = Buffer.concat([decipher.update(Buffer.from(envelope.ciphertext, 'base64')), decipher.final()])
  try {
    return JSON.parse(plaintext.toString('utf8'))
  } finally {
    plaintext.fill(0)
  }
}

export async function writeInventory(path, inventory, encodedKey) {
  await writeFile(path, encryptInventory(inventory, encodedKey), { mode: 0o600, flag: 'wx' })
}

export async function readInventory(path, encodedKey) {
  return decryptInventory(await readFile(path, 'utf8'), encodedKey)
}
