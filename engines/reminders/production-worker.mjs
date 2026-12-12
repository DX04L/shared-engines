import {createWorker} from './worker.mjs'
import {sendPush,b64u} from './webpush.mjs'
import {resolveIdentity} from './firebase-auth.mjs'
const reply=(body,status=200)=>Response.json(body,{status,headers:{'Cache-Control':'no-store'}})
const jsonType=req=>req.headers.get('Content-Type')?.split(';')[0].trim()==='application/json'
function vapid(env){
 const v=JSON.parse(env.REMINDER_VAPID_JSON||'null')
 if(!v||typeof v.publicKey!=='string'||typeof v.privateKey!=='string'||typeof v.subject!=='string')throw Error('missing VAPID')
 return v
}
// Authenticated read-only deployment diagnostic. Never return keys, account IDs or reminder text.
async function preflight(env){
 const db=env.DB
 if(!db?.prepare)return reply({ready:false,error:'database binding'},503)
 try{
  await db.prepare('SELECT uid,id,rev,source,title,due,state,available,lease FROM reminders LIMIT 0').all()
  await db.prepare('SELECT uid,id,rev,device,outcome,status,attempted,tries FROM reminder_delivery LIMIT 0').all()
  await db.prepare('SELECT uid,device_id,endpoint,p256dh,auth,key,expires FROM reminder_devices LIMIT 0').all()
 }catch{return reply({ready:false,error:'database schema'},503)}
 try{
  const v=vapid(env),p=b64u.dec(v.publicKey),d=b64u.dec(v.privateKey)
  if(p.length!==65||p[0]!==4||d.length!==32||!(/^(https:\/\/|mailto:)/.test(v.subject)))throw Error('key format')
  const algorithm={name:'ECDSA',namedCurve:'P-256'}
  const pub=await crypto.subtle.importKey('raw',p,algorithm,false,['verify'])
  const priv=await crypto.subtle.importKey('jwk',{kty:'EC',crv:'P-256',x:b64u.enc(p.slice(1,33)),y:b64u.enc(p.slice(33)),d:v.privateKey,ext:true},algorithm,false,['sign'])
  const data=new TextEncoder().encode('reminder-deployment-check')
  const sig=await crypto.subtle.sign({name:'ECDSA',hash:'SHA-256'},priv,data)
  if(!await crypto.subtle.verify({name:'ECDSA',hash:'SHA-256'},pub,sig,data))throw Error('key mismatch')
 }catch{return reply({ready:false,error:'notification key'},503)}
 if(!env.REMINDER_DEVICE_SITE||!env.REMINDER_DEVICE_PROJECT)return reply({ready:false,error:'device scope'},503)
 return reply({ready:true,deliveryEnabled:env.REMINDER_DELIVERY_ENABLED==='1'})
}
function decode(v){
 if(!v)return undefined
 if('stringValue'in v)return v.stringValue
 if('booleanValue'in v)return v.booleanValue
 if('mapValue'in v)return fields(v.mapValue)
 return undefined
}
function fields(d){return Object.fromEntries(Object.entries(d?.fields||{}).map(([k,v])=>[k,decode(v)]))}
const endpointOK=s=>{try{const u=new URL(s);return u.protocol==='https:'&&!u.username&&!u.password&&!u.port&&['fcm.googleapis.com','updates.push.services.mozilla.com','web.push.apple.com'].includes(u.hostname)}catch{return false}}
const keyOK=(s,min,max)=>typeof s==='string'&&s.length>=min&&s.length<=max&&/^[A-Za-z0-9_-]+$/.test(s)
async function device(req,env,p,identity){
 if(!env.REMINDER_DEVICE_SITE||!env.REMINDER_DEVICE_PROJECT||identity.deviceSite!==env.REMINDER_DEVICE_SITE||identity.project!==env.REMINDER_DEVICE_PROJECT)return reply({error:'device scope'},403)
 const {deviceId,action}=p
 if(!/^[a-f0-9]{40}$/.test(deviceId||'')||Object.keys(p).some(k=>!['action','deviceId'].includes(k)))return reply({error:'device id'},400)
 const uid=identity.principal
 if(action==='device_disable'){
  await env.DB.prepare('DELETE FROM reminder_devices WHERE uid=? AND device_id=?').bind(uid,deviceId).run()
  return reply({enabled:false})
 }
 if(action==='device_status'){
  const r=await env.DB.prepare('SELECT expires FROM reminder_devices WHERE uid=? AND device_id=? AND expires>?').bind(uid,deviceId,Date.now()).first()
  return reply({enabled:!!r,expires:r?.expires||null})
 }
 // Opt-in: verify the current LF subscription under the caller's own Firestore rules.
 const r=await fetch('https://firestore.googleapis.com/v1/projects/'+identity.project+'/databases/(default)/documents/push_subs/'+deviceId,{headers:{Authorization:'Bearer '+identity.token},redirect:'error',signal:AbortSignal.timeout(5000)})
 if(!r.ok)return reply({error:'subscription unavailable'},403)
 const s=fields(await r.json()),v=vapid(env)
 if(s.uid!==identity.uid||s.email!==identity.email||s.site!==identity.deviceSite||s.key!==v.publicKey||!endpointOK(s.endpoint)||!keyOK(s.keys?.p256dh,80,100)||!keyOK(s.keys?.auth,20,30))return reply({error:'invalid subscription'},403)
 const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(identity.uid+s.endpoint))
 const hash=[...new Uint8Array(bytes)].slice(0,20).map(n=>n.toString(16).padStart(2,'0')).join('')
 if(hash!==deviceId)return reply({error:'ownership'},403)
 const expires=Date.now()+30*86400000
 await env.DB.prepare('INSERT INTO reminder_devices(uid,device_id,endpoint,p256dh,auth,key,expires) VALUES(?,?,?,?,?,?,?) ON CONFLICT(uid,device_id) DO UPDATE SET endpoint=excluded.endpoint,p256dh=excluded.p256dh,auth=excluded.auth,key=excluded.key,expires=excluded.expires').bind(uid,deviceId,s.endpoint,s.keys.p256dh,s.keys.auth,s.key,expires).run()
 return reply({enabled:true,expires})
}
const service=createWorker({
 scope:'private-reminder',
 authorize:async(req,env,action,source)=>{
  const identity=await resolveIdentity(req,env)
  if(!identity)return null
  if(['set','cancel'].includes(action)&&!identity.sources.includes(source))return null
  return identity.principal
 },
 devices:async(uid,{signal},env)=>{
  if(signal.aborted)throw Error('aborted')
  const identities=JSON.parse(env.REMINDER_IDENTITIES_JSON||'[]')
  if(!identities.some(x=>x.principal===uid&&x.deviceSite===env.REMINDER_DEVICE_SITE&&x.project===env.REMINDER_DEVICE_PROJECT))return []
  const {results}=await env.DB.prepare('SELECT endpoint,p256dh,auth,key FROM reminder_devices WHERE uid=? AND expires>? LIMIT 20').bind(uid,Date.now()).all()
  return results.map(r=>({uid,enabled:true,endpoint:r.endpoint,keys:{p256dh:r.p256dh,auth:r.auth},key:r.key}))
 },
 send:(subscription,payload,key,opts)=>sendPush(subscription,{...payload,title:'Reminder',url:'./reminder/'},key,opts),
 preview:false
})
export default {
 async fetch(req,env){
  if(req.method!=='POST'||new URL(req.url).pathname!=='/reminders')return reply({error:'route'},404)
  if(!jsonType(req))return reply({error:'json'},415)
  try{
   const body=await req.clone().text()
   if(body.length>4096)return reply({error:'size'},413)
   let p;try{p=JSON.parse(body)}catch{return reply({error:'json'},400)}
   if(p?.action==='preflight'){
    if(Object.keys(p).length!==1)return reply({error:'command'},400)
    if(!await resolveIdentity(req,env))return reply({error:'forbidden'},403)
    return await preflight(env)
   }
   if(['device_enable','device_disable','device_status'].includes(p?.action)){
    const identity=await resolveIdentity(req,env)
    if(!identity)return reply({error:'forbidden'},403)
    return await device(req,env,p,identity)
   }
   return await service.fetch(req,env)
  }catch{return reply({error:'unavailable'},503)}
 },
 async scheduled(event,env){
  if(env.REMINDER_DELIVERY_ENABLED!=='1')return {paused:true}
  return service.scheduled(event,{...env,VAPID:vapid(env)})
 }
}
