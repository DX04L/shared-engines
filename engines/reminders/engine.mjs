import { validInstant } from './time.mjs'
const query = (db, sql, ...args) => db.prepare(sql).bind(...args)
export async function save(db, uid, p, now = Date.now()) {
  if (
    !p ||
    typeof p !== 'object' ||
    typeof uid !== 'string' ||
    !uid.trim() ||
    uid.length > 256
  )
    throw Error('invalid input')
  const { id, source, rev, title, at, action } = p
  const cancel = action === 'cancel'
  const due = typeof at === 'string' ? Date.parse(at) : NaN
  if (
    !uid ||
    typeof id !== 'string' ||
    !/^[\w.-]{1,120}$/.test(id) ||
    !(typeof source === 'string' && /^[a-z][a-z0-9_-]{0,40}$/.test(source)) ||
    !Number.isSafeInteger(rev) ||
    rev < 1 ||
    !['set', 'cancel'].includes(action)
  )
    throw Error('invalid input')
  if (
    !cancel &&
    (typeof title !== 'string' ||
      !title.trim() ||
      title.length > 150 ||
      !validInstant(at))
  )
    throw Error('invalid schedule')
  const old = await query(
    db,
    'SELECT * FROM reminders WHERE uid=? AND id=?',
    uid,
    id,
  ).first()
  if (old && (old.rev > rev || old.source !== source)) throw Error('conflict')
  if (old?.rev === rev) {
    if (
      cancel
        ? old.state === 'cancelled'
        : old.title === title && due === old.due && old.state !== 'cancelled'
    )
      return old
    throw Error('conflict')
  }
  if (!cancel && due <= now) throw Error('invalid schedule')
  const row = await query(
    db,
    `INSERT INTO reminders(uid,id,rev,source,title,due,state,available)
 VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(uid,id) DO UPDATE SET rev=excluded.rev,
 title=excluded.title,due=excluded.due,state=excluded.state,available=excluded.available,
 attempts=0,lease=NULL WHERE reminders.rev<excluded.rev AND reminders.source=excluded.source RETURNING *`,
    uid,
    id,
    rev,
    source,
    cancel ? '' : title,
    cancel ? 0 : due,
    cancel ? 'cancelled' : 'pending',
    cancel ? 0 : due,
  ).first()
  if (!row) {
    const current = await query(
      db,
      'SELECT * FROM reminders WHERE uid=? AND id=?',
      uid,
      id,
    ).first()
    if (
      current?.rev === rev &&
      current.source === source &&
      (cancel
        ? current.state === 'cancelled'
        : current.title === title &&
          current.due === due &&
          current.state !== 'cancelled')
    )
      return current
    throw Error('conflict')
  }
  return row
}
export { tick, drain } from './dispatch.mjs'
