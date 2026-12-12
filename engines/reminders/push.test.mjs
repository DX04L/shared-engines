import assert from 'node:assert/strict'
import { sendPush, b64u } from './webpush.mjs'
const key = async (name, ops) =>
  crypto.subtle.generateKey({ name, namedCurve: 'P-256' }, true, ops)
const raw = async (k) =>
  b64u.enc(await crypto.subtle.exportKey('raw', k.publicKey))
const app = await key('ECDSA', ['sign', 'verify'])
const browser = await key('ECDH', ['deriveBits'])
const v = {
  publicKey: await raw(app),
  privateKey: (await crypto.subtle.exportKey('jwk', app.privateKey)).d,
  subject: 'mailto:test@example.invalid',
}
const sub = {
  endpoint: 'https://web.push.apple.com/test',
  keys: {
    p256dh: await raw(browser),
    auth: b64u.enc(crypto.getRandomValues(new Uint8Array(16))),
  },
}
let calls = 0
globalThis.fetch = async (url, req) => {
  calls++
  assert.equal(url.origin, 'https://web.push.apple.com')
  assert.equal(req.redirect, 'error')
  assert.equal(req.headers.TTL, '42')
  assert.equal(req.headers.Topic, 'example')
  assert.equal(req.headers['Content-Encoding'], 'aes128gcm')
  assert.ok(!Buffer.from(req.body).includes('secret'))
  const [h, p, s] = req.headers.Authorization.split('t=')[1]
    .split(',')[0]
    .split('.')
  assert.equal(JSON.parse(Buffer.from(p, 'base64url')).aud, url.origin)
  assert.ok(
    await crypto.subtle.verify(
      { name: 'ECDSA', hash: 'SHA-256' },
      app.publicKey,
      b64u.dec(s),
      Buffer.from(h + '.' + p),
    ),
  )
  return new Response(null, { status: 201 })
}
const opts = { topic: 'example', ttl: 42 }
assert.ok((await sendPush(sub, { body: 'secret' }, v, opts)).ok)
for (const endpoint of [
  'https://example.invalid/test',
  'https://web.push.apple.com.example.invalid/test',
  'http://web.push.apple.com/test',
])
  assert.equal((await sendPush({ ...sub, endpoint }, {}, v, opts)).status, 400)
assert.equal(calls, 1)
console.log('PASS Web Push (mock transport)')
