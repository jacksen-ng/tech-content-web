import { createServer } from 'node:http'
import { readdir, readFile } from 'node:fs/promises'

if (process.env.AUTH_PROOF_FIXTURE !== '1') throw new Error('Isolated test inbox only')
const escape = (value) => value.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')
createServer(async (_request, response) => {
  const messages = []
  for (const name of await readdir('/evidence/outbox').catch(() => [])) {
    if (!/^[a-f0-9]{64}\.json$/.test(name)) continue
    const mail = JSON.parse(await readFile(`/evidence/outbox/${name}`, 'utf8'))
    const url = mail.text.match(/http:\/\/localhost:3420\/auth\/callback#token=[a-zA-Z]+/)?.[0]
    if (url) messages.push(`<li><a href="${escape(url)}">${escape(mail.to[0])} のテストメール</a></li>`)
  }
  response.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' })
  response.end(`<html lang="ja"><title>Local auth test inbox</title><h1>ローカル検証用受信箱</h1><p>実際のメールは送信されていません。</p><ul>${messages.join('')}</ul></html>`)
}).listen(3421, '0.0.0.0')
