import assert from 'node:assert/strict'
import {linkedReminder} from './link.mjs'
const rows=new Map()
const reply=(status,data)=>({status,ok:status>=200&&status<300,json:async()=>data})
const post=async p=>{
 const old=rows.get(p.id)
 if(p.action==='get')return old?reply(200,old):reply(404,{})
 if(old&&(p.rev<old.rev||old.source!==p.source))return reply(409,{})
 const next={id:p.id,rev:p.rev,source:p.source,title:p.action==='cancel'?'':p.title,due:p.action==='cancel'?0:Date.parse(p.at),state:p.action==='cancel'?'cancelled':'pending'}
 if(old&&p.rev===old.rev&&JSON.stringify(old)!==JSON.stringify(next))return reply(409,{})
 rows.set(p.id,next);return reply(200,next)
}
const digest=async v=>v.includes('dx-todo')?'b'.repeat(64):'a'.repeat(64)
const a=linkedReminder({source:'lf-todo',recordId:'task-1',post,digest})
const b=linkedReminder({source:'lf-todo',recordId:'task-1',post,digest})
const dx=linkedReminder({source:'dx-todo',recordId:'task-1',post,digest})
assert.equal(await a.id,await b.id);assert.notEqual(await a.id,await dx.id)
assert.equal(await a.read(),null)
const at='2030-01-01T21:00:00+08:00'
const p={title:'提醒',at,expectedRev:0}
assert.equal((await a.set({...p,final:false})).state,'draft')
assert.equal((await a.set({...p,ambiguous:true})).state,'clarify')
assert.equal((await a.set(p)).state,'pending')
assert.equal((await a.set(p)).row.rev,1)
assert.equal((await b.read()).title,'提醒')
await b.set({...p,expectedRev:1,title:'改期'})
assert.equal((await a.read()).title,'改期')
await assert.rejects(a.set({...p,title:'stale'}),e=>e.status===409)
assert.equal((await a.cancel(2)).state,'cancelled')
assert.equal((await b.read()).state,'cancelled')
await assert.rejects(b.set({...p,expectedRev:1}),e=>e.status===409)
assert.equal(await dx.read(),null)
console.log('PASS linked reminder: shared record, edits, cancel, stale conflict, isolation')
