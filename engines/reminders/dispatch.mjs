const sql = (db, q, ...args) => db.prepare(q).bind(...args)
const live = "state IN ('pending','sending')"
const minute = 60000
async function digest(value) {
  const bytes = await crypto.subtle.digest(
    'SHA-256',
    new TextEncoder().encode(value),
  )
  return Array.from(new Uint8Array(bytes), (n) =>
    n.toString(16).padStart(2, '0'),
  ).join('')
}
async function timed(fn, ms) {
  const controller = new AbortController()
  let timer
  try {
    return await Promise.race([
      Promise.resolve().then(() => fn(controller.signal)),
      new Promise((_, reject) => {
        timer = setTimeout(() => {
          controller.abort()
          reject(Error('timeout'))
        }, ms)
      }),
    ])
  } finally {
    clearTimeout(timer)
  }
}
export async function tick(
  db,
  devices,
  vapid,
  send,
  now = Date.now(),
  options = {},
) {
  const {
    maxLateMs = 3600000,
    timeoutMs = 5000,
    scope = 'default',
    preview = false,
  } = options
  if (
    !vapid?.publicKey ||
    !Number.isSafeInteger(maxLateMs) ||
    maxLateMs < 1 ||
    !Number.isInteger(timeoutMs) ||
    timeoutMs < 1 ||
    timeoutMs > 15000 ||
    !scope
  )
    throw Error('invalid config')
  const start = Date.now()
  const clock = () => now + (Date.now() - start)
  const metrics = {
    claimed: 0,
    sends: 0,
    accepted: 0,
    errors: 0,
    maxLagMs: 0,
    states: {},
  }
  // A single indexed scan, then conditional claims only as each lane becomes free.
  const { results } = await sql(
    db,
    `SELECT uid,id,rev FROM reminders INDEXED BY reminder_queue WHERE ${live}
 AND available<=? ORDER BY available,uid,id LIMIT 20`,
    now,
  ).all()
  async function processOne({ uid, id, rev }) {
    const key = [uid, id, rev],
      lease = crypto.randomUUID()
    const claimed = clock()
    const r = await sql(
      db,
      `UPDATE reminders SET state='sending',lease=?,available=?,attempts=attempts+1
 WHERE uid=? AND id=? AND rev=? AND ${live} AND available<=? RETURNING *`,
      lease,
      claimed + 120000,
      ...key,
      now,
    ).first()
    if (!r) return
    metrics.claimed++
    metrics.maxLagMs = Math.max(metrics.maxLagMs, clock() - r.due)
    const expires = r.due + maxLateMs
    const last = r.attempts >= 5
    let state = last ? 'failed' : 'pending'
    const finish = async () => {
      const next = Math.min(expires, now + minute * 2 ** (r.attempts - 1))
      const updated = await sql(
        db,
        `UPDATE reminders SET state=?,available=?,lease=NULL WHERE uid=? AND id=? AND rev=? AND lease=? RETURNING state`,
        state,
        next,
        ...key,
        lease,
      ).first()
      if (updated) metrics.states[state] = (metrics.states[state] || 0) + 1
    }
    if (clock() >= expires) {
      state = 'expired'
      return finish()
    }
    const history = (
      await sql(
        db,
        'SELECT device,outcome FROM reminder_delivery WHERE uid=? AND id=? AND rev=?',
        ...key,
      ).all()
    ).results
    const outcomes = new Map(history.map((d) => [d.device, d.outcome]))
    const partial = () => Array.from(outcomes.values()).includes('accepted')
    let list
    try {
      list = await timed((signal) => devices(uid, { signal }), timeoutMs)
      if (!Array.isArray(list)) throw Error('directory')
    } catch {
      metrics.errors++
      if (last && partial()) state = 'partial'
      return finish()
    }
    const targets = new Map()
    for (const s of list) {
      if (
        s?.uid !== uid ||
        s.enabled !== true ||
        !s.keys ||
        s.key !== vapid.publicKey ||
        typeof s.endpoint !== 'string' ||
        !s.endpoint.startsWith('https://')
      )
        continue
      const hash = await digest(s.endpoint)
      if (!['accepted', 'gone', 'rejected'].includes(outcomes.get(hash)))
        targets.set(hash, s)
    }
    const topic = (await digest(JSON.stringify([scope, uid, id, rev]))).slice(
      0,
      32,
    )
    const queue = [...targets]
    // Bound each subscription batch. Recheck ownership immediately before dispatch.
    while (queue.length) {
      if (clock() >= expires || clock() - claimed >= 90000) break
      if (
        !(await sql(
          db,
          'SELECT 1 FROM reminders WHERE uid=? AND id=? AND rev=? AND lease=?',
          ...key,
          lease,
        ).first())
      )
        return
      await Promise.all(
        queue.splice(0, 4).map(async ([hash, s]) => {
          let result
          metrics.sends++
          try {
            result = await timed(
              (signal) =>
                send(
                  s,
                  {
                    event: 'personalReminder',
                    body: preview === true ? r.title : '您有一則提醒',
                    tag: topic,
                  },
                  vapid,
                  {
                    signal,
                    topic,
                    ttl: Math.max(0, Math.floor((expires - clock()) / 1000)),
                  },
                ),
              timeoutMs,
            )
          } catch {
            metrics.errors++
          }
          const status = Number.isInteger(result?.status) ? result.status : 0
          const outcome = result?.ok
            ? 'accepted'
            : [404, 410].includes(status)
              ? 'gone'
              : status >= 400 &&
                  status < 500 &&
                  ![408, 425, 429].includes(status)
                ? 'rejected'
                : 'retry'
          if (outcome === 'accepted') metrics.accepted++
          await sql(
            db,
            `INSERT INTO reminder_delivery(uid,id,rev,device,outcome,status,attempted,tries)
 VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(uid,id,rev,device) DO UPDATE SET
 outcome=excluded.outcome,status=excluded.status,attempted=excluded.attempted,tries=tries+1
 WHERE reminder_delivery.outcome!='accepted'`,
            ...key,
            hash,
            outcome,
            status,
            clock(),
          ).run()
          outcomes.set(hash, outcome)
        }),
      )
    }
    const values = [...outcomes.values()]
    if (!values.length && !queue.length) state = last ? 'no_device' : 'pending'
    else if (!queue.length && values.every((x) => x === 'accepted'))
      state = 'accepted'
    else if (!last && (queue.length || values.includes('retry')))
      state = 'pending'
    else state = partial() ? 'partial' : 'failed'
    await finish()
  }
  async function lane() {
    while (results.length && Date.now() - start < 30000) {
      const item = results.shift()
      try {
        await processOne(item)
      } catch {
        metrics.errors++
      }
    }
  }
  await Promise.all([lane(), lane()])
  return metrics
}

// Drain bounded batches under a single scheduler invocation.
export async function drain(
  db,
  devices,
  vapid,
  send,
  now = Date.now(),
  options = {},
) {
  const start = Date.now()
  const batches = []
  for (let i = 0; i < 4 && Date.now() - start < 30000; i++) {
    const batch = await tick(
      db,
      devices,
      vapid,
      send,
      now + (Date.now() - start),
      options,
    )
    batches.push(batch)
    if (batch.claimed < 20 || batch.errors) break
  }
  return batches
}
