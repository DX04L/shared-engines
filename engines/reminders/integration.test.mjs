import assert from 'node:assert/strict'
import {test} from 'node:test'
import {DatabaseSync} from 'node:sqlite'
import {readFileSync} from 'node:fs'
import {createWorker} from './worker.mjs'
import {tick,save} from './engine.mjs'
const fixture=()=>{
 const sqlite=new DatabaseSync(':memory:')
 sqlite.exec(readFileSync(new URL('./schema.sql',import.meta.url),'utf8'))
 sqlite.exec(readFileSync(new URL('./device-schema.sql',import.meta.url),'utf8'))
 const db={prepare:q=>({bind:(...a)=>({first:()=>sqlite.prepare(q).get(...a),all:()=>({results:sqlite.prepare(q).all(...a)}),run:()=>sqlite.prepare(q).run(...a)})})}
 const worker=createWorker({scope:'test',authorize:async(req,env,action,source)=>{
 const token=req.headers.get('Authorization')
 const owner=token==='Bearer LF'||token==='Bearer DX'?'owner':token==='Bearer OTHER'?'other':null
 return owner&&(!source||['lf-todo','dx-todo','manual','pinky-brain-dump'].includes(source))?owner:null
 },devices:()=>[],send:()=>({ok:true})})
 const post=(p,token='LF')=>worker.fetch(new Request('https://reminder.internal/reminders',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify(p)}),{DB:db})
 return {sqlite,db,post}
}
const at='2030-01-01T09:00:00+08:00',due=Date.parse(at)
const cmd=(id,source='lf-todo')=>({action:'set',id,source,rev:1,title:'test '+id,at})
const body=async(res,status=200)=>{assert.equal(res.status,status);return res.json()}
test('LF and DX API clients share canonical row, edits and cancellation; other identity isolated',async()=>{
 const {post,sqlite}=fixture()
 const p=cmd('linked-a');await body(await post(p));await body(await post(p));
 assert.equal((await body(await post({action:'list'},'DX'))).length,1)
 assert.equal((await body(await post({action:'get',id:p.id},'DX'))).title,p.title)
 const changed={...p,rev:2,title:'edited from DX'};await body(await post(changed,'DX'))
 assert.equal((await body(await post({action:'get',id:p.id}))).title,changed.title)
 await body(await post({...p,rev:2,title:'stale competing edit'}),409)
 await body(await post({action:'cancel',id:p.id,source:p.source,rev:3},'DX'))
 assert.equal((await body(await post({action:'get',id:p.id}))).state,'cancelled')
 await body(await post(changed),409)
 await body(await post({action:'get',id:p.id},'OTHER'),404)
 assert.equal((await body(await post({action:'list'},'OTHER'))).length,0)
 await body(await post({action:'list'},'INVALID'),403)
 assert.equal(sqlite.prepare('SELECT count(*) AS n FROM reminders').get().n,1)
 sqlite.close()
})
test('concurrent edits and cancellation tombstone reject stale creation; immutable source',async()=>{
 const {post,sqlite}=fixture();const p=cmd('race')
 const r=await Promise.all([post(p),post({...p,title:'competing'})]);assert.deepEqual(r.map(x=>x.status).sort(),[200,409])
 await body(await post({...p,source:'dx-todo',rev:2}),409)
 const q=cmd('deleted');await body(await post({action:'cancel',id:q.id,source:q.source,rev:1}))
 await body(await post(q),409)
 await body(await post({...q,rev:2}));assert.equal((await body(await post({action:'get',id:q.id}))).state,'pending')
 sqlite.close()
})
test('scheduler overlap, per-device isolation, retries, cancel and no early delivery using real SQLite',async()=>{
 const {db,sqlite}=fixture();const p=cmd('scheduled'),c=cmd('cancelled')
 await save(db,'owner',p,0);await save(db,'owner',c,0);await save(db,'owner',{action:'cancel',id:c.id,source:c.source,rev:2},0)
 const s=(uid,id)=>({uid,enabled:true,endpoint:'https://fcm.googleapis.com/'+id,keys:{},key:'k'})
 const first=s('owner','a'),second=s('owner','b'),other=s('other','c')
 const sent=[];const devices=async()=>[first,first,second,other]
 const send=async(sub,payload)=>{assert.equal(payload.body,'您有一則提醒');sent.push(sub.endpoint);return {ok:sub===first||sent.filter(x=>x===second.endpoint).length>1,status:sub===first?201:503}}
 const run=t=>tick(db,devices,{publicKey:'k'},send,t)
 await run(due-1);assert.equal(sent.length,0)
 await Promise.all([run(due),run(due)]);assert.deepEqual(sent.slice().sort(),[first.endpoint,second.endpoint].sort())
 await run(due+60000);assert.deepEqual(sent.slice().sort(),[first.endpoint,second.endpoint,second.endpoint].sort())
 await run(due+120000);assert.equal(sent.length,3)
 assert.equal(sqlite.prepare('SELECT state FROM reminders WHERE id=?').get(p.id).state,'accepted')
 assert.equal(sqlite.prepare('SELECT count(*) AS n FROM reminder_delivery').get().n,2)
 sqlite.close()
})
test('40 scheduled reminders with two devices, overlapping invocations and no duplicate accepted sends',async()=>{
 const {db,sqlite}=fixture();for(let i=0;i<40;i++)await save(db,'owner',cmd('batch-'+i),0)
 const devices=()=>['a','b'].map(id=>({uid:'owner',enabled:true,endpoint:'https://fcm.googleapis.com/'+id,key:'k',keys:{}}))
 const sent=new Set();let attempts=0
 const send=async(s,p)=>{attempts++;sent.add(s.endpoint+'|'+p.tag);return {ok:true,status:201}}
 await Promise.all([tick(db,devices,{publicKey:'k'},send,due),tick(db,devices,{publicKey:'k'},send,due)])
 await tick(db,devices,{publicKey:'k'},send,due+60000)
 await tick(db,devices,{publicKey:'k'},send,due+120000)
 assert.equal(attempts,80);assert.equal(sent.size,80)
 assert.equal(sqlite.prepare("SELECT count(*) AS n FROM reminders WHERE state='accepted'").get().n,40)
 sqlite.close()
})
