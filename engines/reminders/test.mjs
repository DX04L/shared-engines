import { DatabaseSync } from 'node:sqlite'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { save, tick } from './engine.mjs'
const sql = new DatabaseSync(':memory:')
sql.exec(readFileSync(new URL('./schema.sql', import.meta.url), 'utf8'))
const db = {
  prepare: (q) => ({
    bind: (...a) => ({
      first: () => sql.prepare(q).get(...a),
      all: () => ({ results: sql.prepare(q).all(...a) }),
      run: () => sql.prepare(q).run(...a),
    }),
  }),
}
const p = {
  id: 'a',
  source: 'web',
  action: 'set',
  title: '拿包裹',
  rev: 1,
  at: '2030-01-01T21:00:00+08:00',
}
const put = (x) => save(db, 'me', { ...p, ...x }, 0)
const t = Date.parse(p.at)
await assert.rejects(put({ at: '2030-01-01T21:00' }))
await put()
await put()
await assert.rejects(put({ title: 'changed' }))
await put({ rev: 2, at: new Date(t + 60000).toISOString() })
await put({ id: 'b' })
await put({ id: 'b', action: 'cancel', rev: 2 })
await assert.rejects(put({ id: 'b' }))
let sent = []
const device = (uid) => ({
  site: 'lf',
  uid,
  key: 'k',
  enabled: true,
  endpoint: 'https://fcm.googleapis.com/' + uid,
  keys: {},
})
const run = (now, ok = true) =>
  tick(
    db,
    () => ['me', 'other', 'me'].map(device),
    { publicKey: 'k' },
    async (s) => {
      sent.push(s.uid)
      return { ok }
    },
    now,
  )
await run(t)
assert.deepEqual(sent, [])
await Promise.all([run(t + 60000), run(t + 60000)])
assert.deepEqual(sent, ['me'])
await put({ id: 'c' })
await run(t, false)
await run(t + 1000)
assert.equal(sent.length, 2)
await run(t + 60000)
assert.equal(sent.length, 3)
console.log('PASS')
// Second Brain and App must have independent storage, even for identical ids.
const brain = new DatabaseSync(':memory:')
brain.exec(readFileSync(new URL('./schema.sql', import.meta.url), 'utf8'))
const brainDB = {
  prepare: (q) => ({
    bind: (...a) => ({
      first: () => brain.prepare(q).get(...a),
      all: () => ({ results: brain.prepare(q).all(...a) }),
      run: () => brain.prepare(q).run(...a),
    }),
  }),
}
await save(brainDB, 'me', { ...p, title: 'private' }, 0)
await put({ rev: 3, action: 'cancel' })
await run(t + 120000)
assert.equal(sent.length, 3)
const inbox = []
await tick(
  brainDB,
  () => [device('me')],
  { publicKey: 'k' },
  async (s, msg) => {
    inbox.push(msg.body)
    return { ok: true }
  },
  t,
  { preview: true },
)
assert.deepEqual(inbox, ['private'])
console.log('PASS independent databases')
import { prepareReminder, reminderClient } from './client.mjs'
assert.equal(prepareReminder({ ...p, final: false }).state, 'draft')
assert.equal(prepareReminder({ ...p, ambiguous: true }).state, 'clarify')
assert.equal(prepareReminder({ ...p, at: '晚上九點' }).state, 'clarify')
assert.deepEqual(prepareReminder(p).command, p)
await assert.rejects(reminderClient(async () => Response.json({}))(p))
await assert.rejects(
  reminderClient(async () => new Response(null, { status: 503 }))(p),
)
console.log('PASS command confirmation')
