import { save, drain } from './engine.mjs'
function reply(body, status = 200) {
  return Response.json(body, {
    status,
    headers: { 'Cache-Control': 'no-store' },
  })
}
function publicRow({ id, rev, source, title, due, state }) {
  return { id, rev, source, title, due, state }
}

// Bind one separate Worker and DB per trust boundary. No caller-controlled routing.
export function createWorker({
  authorize,
  devices,
  send,
  scope,
  preview = false,
  maxLateMs,
  timeoutMs,
}) {
  if (
    typeof scope !== 'string' ||
    !scope.trim() ||
    ![authorize, devices, send].every((f) => typeof f === 'function')
  )
    throw Error('invalid config')
  return {
    async fetch(req, env) {
      if (req.method !== 'POST' || new URL(req.url).pathname !== '/reminders')
        return reply({ error: 'route' }, 404)
      if (
        req.headers.get('content-type')?.split(';')[0].trim() !==
        'application/json'
      )
        return reply({ error: 'json required' }, 415)
      let p
      try {
        const body = await req.text()
        if (body.length > 4096) return reply({ error: 'too large' }, 413)
        p = JSON.parse(body)
      } catch {
        return reply({ error: 'json' }, 400)
      }
      const fields = {
        set: ['action', 'id', 'source', 'rev', 'title', 'at'],
        cancel: ['action', 'id', 'source', 'rev'],
        list: ['action', 'limit', 'offset'],
        get: ['action', 'id'],
      }
      if (
        typeof p?.action !== 'string' ||
        !Object.hasOwn(fields, p.action) ||
        Object.keys(p).some((k) => !fields[p.action].includes(k))
      )
        return reply({ error: 'command' }, 400)
      let uid
      try {
        uid = await authorize(req, env, p.action, p.source)
      } catch {}
      if (typeof uid !== 'string' || !uid.trim() || uid.length > 256)
        return reply({ error: 'forbidden' }, 403)
      try {
        const db = env.DB
        if (p.action === 'get') {
          if (typeof p.id !== 'string') return reply({ error: 'id' }, 400)
          const r = await db
            .prepare('SELECT * FROM reminders WHERE uid=? AND id=?')
            .bind(uid, p.id)
            .first()
          return r ? reply(publicRow(r)) : reply({ error: 'missing' }, 404)
        }
        if (p.action === 'list') {
          const { limit = 50, offset = 0 } = p
          if (
            !Number.isSafeInteger(limit) ||
            limit < 1 ||
            limit > 100 ||
            !Number.isSafeInteger(offset) ||
            offset < 0
          )
            return reply({ error: 'page' }, 400)
          const { results } = await db
            .prepare(
              'SELECT * FROM reminders WHERE uid=? ORDER BY due DESC,id DESC LIMIT ? OFFSET ?',
            )
            .bind(uid, limit, offset)
            .all()
          return reply(results.map(publicRow))
        }
        return reply(publicRow(await save(db, uid, p)))
      } catch (e) {
        if (e.message === 'conflict') return reply({ error: 'conflict' }, 409)
        if (['invalid input', 'invalid schedule'].includes(e.message))
          return reply({ error: e.message }, 400)
        return reply({ error: 'unavailable' }, 503)
      }
    },
    async scheduled(_event, env) {
      const metrics = await drain(
        env.DB,
        (uid, opts) => devices(uid, opts, env),
        env.VAPID,
        (s, p, key, opts) => send(s, p, key, opts, env),
        Date.now(),
        { scope, preview, maxLateMs, timeoutMs },
      )
      console.log(JSON.stringify(metrics))
      return metrics
    },
  }
}
