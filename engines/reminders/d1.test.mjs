import { Miniflare } from 'miniflare'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { save, tick, drain } from './engine.mjs'
import { createWorker } from './worker.mjs'
const mf = new Miniflare({
  modules: true,
  script: 'export default {fetch(){return new Response("ok")}}',
  d1Databases: ['DB'],
  compatibilityDate: '2025-05-01',
})
try {
  const db = await mf.getD1Database('DB')
  const schema = readFileSync(
    new URL('schema.sql', import.meta.url),
    'utf8',
  ).replace(/\n/g, ' ')
  await db.exec(schema)
  await db.exec(schema)
  const now = Date.now() + 600000
  const cmd = {
    action: 'set',
    id: 'one',
    rev: 1,
    at: new Date(now).toISOString(),
    source: 'dump',
    title: '提醒我 review PR #17 和 API v2',
  }
  const key = { publicKey: 'test' }
  const device = (i) => ({
    uid: 'me',
    endpoint: 'https://example.invalid/' + i,
    keys: {},
    key: 'test',
    enabled: true,
  })
  const directory = () => [
    device(1),
    device(2),
    device(1),
    { ...device(3), enabled: false },
    { ...device(4), uid: 'other' },
  ]
  const sent = []
  let fail = true
  const send = async (s, msg, k, opt) => {
    assert.equal(msg.body, '您有一則提醒')
    assert.equal(opt.topic.length, 32)
    assert.ok(opt.ttl <= 3600)
    sent.push(s.endpoint.at(-1))
    return fail && s.endpoint.endsWith('2')
      ? { status: 503 }
      : { ok: true, status: 201 }
  }
  const worker = createWorker({
    authorize: (req) => req.headers.get('test-user'),
    devices: directory,
    send,
    scope: 'sandbox',
  })
  const api = async (c, user = 'me', expected = 200) => {
    const response = await worker.fetch(
      new Request('https://local/reminders', {
        method: 'POST',
        headers: { 'content-type': 'application/json', 'test-user': user },
        body: JSON.stringify(c),
      }),
      { DB: db },
    )
    const body = await response.json()
    assert.equal(response.status, expected, JSON.stringify(body))
    return body
  }
  await api(cmd, '', 403)
  await api({ ...cmd, uid: 'other' }, 'me', 400)
  for (const at of [
    '九點',
    '2030-01-01T09:00',
    '2030-02-30T09:00Z',
    '2030-01-01T24:00Z',
    '2030-01-01T09:00+15:00',
  ])
    await api({ ...cmd, at }, 'me', 400)
  await Promise.all([api(cmd), api(cmd)])
  await api({ ...cmd, title: '改動' }, 'me', 409)
  const get = (id) => api({ action: 'get', id })
  assert.equal((await get('one')).title, cmd.title)
  await api({ action: 'get', id: 'one' }, 'other', 404)
  assert.deepEqual(await api({ action: 'list' }, 'other'), [])
  const run = (t, fn = send, dir = directory, opt = {}) =>
    tick(db, dir, key, fn, t, opt)
  await Promise.all([run(now), run(now)])
  assert.deepEqual(sent.sort(), ['1', '2'])
  fail = false
  await run(now + 60000)
  assert.deepEqual(sent, ['1', '2', '2'])
  assert.equal((await get('one')).state, 'accepted')
  const rows = await db.prepare('SELECT * FROM reminder_delivery').all()
  assert.equal(rows.results.length, 2)
  assert.ok(!JSON.stringify(rows.results).includes('example.invalid'))
  const put = (id) => api({ ...cmd, id })
  await put('late')
  await run(now + 3600001)
  assert.equal((await get('late')).state, 'expired')
  await put('gone')
  await run(now, async () => ({ status: 410 }))
  assert.equal((await get('gone')).state, 'failed')
  await put('cancel')
  await run(now, send, async () => {
    await api({ action: 'cancel', id: 'cancel', rev: 2, source: 'dump' })
    return directory()
  })
  assert.equal(sent.length, 3)
  await put('timeout')
  await run(now, () => new Promise(() => {}), directory, { timeoutMs: 10 })
  assert.equal((await get('timeout')).state, 'pending')
  await run(now + 60000)
  assert.equal((await get('timeout')).state, 'accepted')
  await put('no-device')
  for (const minutes of [0, 1, 3, 7, 15])
    await run(now + minutes * 60000, send, () => [])
  assert.equal((await get('no-device')).state, 'no_device')
  const start = performance.now()
  for (let i = 0; i < 40; i++) await put('batch' + i)
  const scheduled = performance.now()
  const ids = new Set()
  const batchSend = async (s, msg) => {
    ids.add(msg.tag + s.endpoint)
    return { ok: true }
  }
  let total = 0
  const batches = await drain(db, directory, key, batchSend, now)
  assert.equal(batches.length, 3)
  for (const m of batches.slice(0, 2)) {
    assert.ok(m.maxLagMs < 30000)
    assert.equal(m.errors, 0)
    assert.equal(m.states.accepted, 20)
    total += m.sends
    console.log(m)
  }
  assert.equal(total, 80)
  assert.equal(ids.size, 80)
  console.log({
    writeMs: scheduled - start,
    dispatchMs: performance.now() - scheduled,
  })
  const plan = await db
    .prepare(
      "EXPLAIN QUERY PLAN SELECT uid,id,rev FROM reminders INDEXED BY reminder_queue WHERE state IN ('pending','sending') AND available<=? ORDER BY available,uid,id LIMIT 20",
    )
    .bind(now)
    .all()
  assert.match(JSON.stringify(plan.results), /reminder_queue/)
  console.log('PASS D1')
} finally {
  await mf.dispose()
}
