const schedule = /^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d{1,3})?)?(Z|[+-]\d\d:\d\d)$/
const query=(db,sql,...args)=>db.prepare(sql).bind(...args)
export async function save(db,uid,p,now=Date.now()){
 const {id,source,rev,title,at,action}=p
 const due=Date.parse(at), cancel=action==='cancel'
 if(!uid || typeof id!=='string'|| !/^[\w.-]{1,120}$/.test(id) ||
 !(typeof source==='string'&&/^[a-z][a-z0-9_-]{0,40}$/.test(source)) ||
 !Number.isSafeInteger(rev)||rev<1|| !['set','cancel'].includes(action))
   throw Error('invalid input')
 const old=await query(db,'SELECT * FROM reminders WHERE uid=? AND id=?',uid,id).first()
 if(old && (old.rev>rev || old.source!==source)) throw Error('conflict')
 if(old?.rev===rev){
   if(cancel ? old.state==='cancelled' : old.title===title && due===old.due && old.state!=='cancelled') return old
   throw Error('conflict')
 }
 if(!cancel && (typeof title!=='string'||!title.trim()||title.length>150||
 typeof at!=='string'||!schedule.test(at)||!(due>now)||
 new Date(at.slice(0,10)+'T00:00:00Z').toJSON()?.slice(0,10)!==at.slice(0,10))) throw Error('invalid schedule')
 const row=await query(db,`INSERT INTO reminders(uid,id,rev,source,title,due,state,available)
 VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(uid,id) DO UPDATE SET rev=excluded.rev,
 title=excluded.title,due=excluded.due,state=excluded.state,available=excluded.available,
 attempts=0,lease=NULL WHERE reminders.rev<excluded.rev AND reminders.source=excluded.source RETURNING *`,
 uid,id,rev,source,cancel?'':title,cancel?0:due,cancel?'cancelled':'pending',cancel?0:due).first()
 if(!row) throw Error('conflict')
 return row
}
export async function tick(db,devices,vapid,send,now=Date.now()){
 const {results}=await query(db,`SELECT uid,id,rev FROM reminders WHERE state IN ('pending','sending')
 AND available<=? ORDER BY available LIMIT 20`,now).all()
 for(const {uid,id,rev} of results){
  const lease=crypto.randomUUID()
  const r=await query(db,`UPDATE reminders SET state='sending',lease=?,available=?,attempts=attempts+1
   WHERE uid=? AND id=? AND rev=? AND state IN ('pending','sending') AND available<=? RETURNING *`,
   lease,now+180000,uid,id,rev,now).first()
  if(!r) continue
  let state=r.attempts>=5?'failed':'pending'
  try{
   const list=await devices(uid)
   const targets=new Map()
   for(const s of list){
    if(s.uid!==uid||!s.endpoint||!s.keys||s.key!==vapid.publicKey||s.enabled!==true) continue
    targets.set(s.endpoint,s)
   }
   if(!await query(db,'SELECT 1 FROM reminders WHERE uid=? AND id=? AND lease=?',uid,id,lease).first()) continue
   const sent=await Promise.allSettled([...targets.values()].map(s=>send(s,{
    event:'personalReminder',body:r.title,tag:'reminder-'+id
   },vapid)))
   const count=sent.filter(x=>x.value?.ok).length
   if(count) state=count===sent.length?'accepted':'partial'
   else if(!targets.size && r.attempts>=5) state='no_device'
  }catch{}
  await query(db,`UPDATE reminders SET state=?,available=?,lease=NULL WHERE uid=? AND id=? AND lease=?`,
   state,now+60000*2**(r.attempts-1),uid,id,lease).run()
 }
}
