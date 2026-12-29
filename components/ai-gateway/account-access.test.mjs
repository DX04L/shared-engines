import assert from 'node:assert/strict';
import { callAccountAI } from './account-access.v1.mjs';

const opts = {task:'account-test', user:'Selected text', models:['mock-model']};
const eligible = {uid:'a', active:true, eligible:true, sharedAi:true};
const calls = [];
const originalFetch = globalThis.fetch;
const originalLog = console.log;
let sharedLookups=0, reservations=0, personalLookups=[], available=true;
let responseStatus=200;
const fakeEnv = key => ({AI_PROVIDER:'gemini', GEMINI_API_KEY:key});
const adapters = {
  personalEnv: async uid => {personalLookups.push(uid);return uid==='a'?fakeEnv('own-a'):uid==='b'?fakeEnv('own-b'):null},
  sharedEnv: async () => {sharedLookups++;return fakeEnv('owner-secret')},
  reserveShared: async uid => {reservations++; if(!available)return false;available=false;return uid==='shared'},
};
globalThis.fetch=async (url,init)=>{
  calls.push({key:init.headers['x-goog-api-key'],body:JSON.parse(init.body)});
  return responseStatus===200
    ? new Response(JSON.stringify({candidates:[{content:{parts:[{text:'answer'}]}}]}))
    : new Response(JSON.stringify({error:{message:'secret detail: own-a owner-secret'}}),{status:responseStatus});
};
console.log=()=>{};
try{
  // Own key never checks or charges shared access.
  let r=await callAccountAI(eligible,adapters,opts);
  assert.equal(r.ok,true,'eligible account must be able to use its own key');
  assert.equal(r.source,'personal');
  assert.equal(calls.at(-1).key,'own-a');
  assert.equal(sharedLookups,0);
  assert.equal(reservations,0);

  // Concurrent callers never share another account's credential.
  let [a,b]=await Promise.all([
    callAccountAI(eligible,adapters,opts),
    callAccountAI({...eligible,uid:'b'},adapters,opts)]);
  assert.equal(a.ok&&b.ok,true);
  assert.deepEqual(calls.slice(-2).map(x=>x.key).sort(),['own-a','own-b']);

  // Invalid personal key is reported, not silently charged to owner.
  responseStatus=403;
  r=await callAccountAI(eligible,adapters,opts);
  assert.equal(r.ok,false);assert.equal(r.why,'key');assert.equal(r.source,'personal');
  assert.equal(sharedLookups,0);assert.equal(reservations,0);
  assert.doesNotMatch(JSON.stringify(r),/own-a|owner-secret|secret detail/);
  responseStatus=200;

  // Fail closed before touching credentials, even if owner share is enabled.
  const oldReads=personalLookups.length, oldCalls=calls.length;
  for(const who of [null,{}, {...eligible,uid:''}, {...eligible,active:false}, {...eligible,eligible:false}, {...eligible,eligible:undefined}]){
    r=await callAccountAI(who,adapters,opts);assert.equal(r.ok,false);
  }
  assert.equal(personalLookups.length,oldReads);assert.equal(calls.length,oldCalls);

  // Missing personal key and disabled share: translation-only, no AI call.
  r=await callAccountAI({...eligible,uid:'shared',sharedAi:false},adapters,opts);
  assert.equal(r.why,'not_configured');assert.equal(sharedLookups,0);

  // For shared quota the host adapter reserves atomically. Two requests, one allowed.
  [a,b]=await Promise.all([
    callAccountAI({...eligible,uid:'shared'},adapters,opts),
    callAccountAI({...eligible,uid:'shared'},adapters,opts)]);
  assert.equal([a,b].filter(x=>x.ok&&x.source==='shared').length,1);
  assert.equal([a,b].filter(x=>x.why==='daily_limit').length,1);
  assert.equal(reservations,2);
  assert.equal(calls.filter(x=>x.key==='owner-secret').length,1);

  // Missing/quota-failed vault and adapters: fail closed, no shared fallback.
  const count=calls.length;
  r=await callAccountAI(eligible,{...adapters,personalEnv:async()=>{throw Error('private secret')}},opts);
  assert.equal(r.why,'service');assert.doesNotMatch(JSON.stringify(r),/private secret/);
  r=await callAccountAI(eligible,{...adapters,personalEnv:async()=>({})},opts);
  assert.equal(r.source,'personal');assert.equal(r.why,'not_configured');
  r=await callAccountAI({...eligible,uid:'shared'},{...adapters,reserveShared:async()=>{throw Error('db secret')}},opts);
  assert.equal(r.why,'service');assert.doesNotMatch(JSON.stringify(r),/db secret/);
  r=await callAccountAI({...eligible,uid:'shared'},{...adapters,sharedEnv:async()=>null},opts);
  assert.equal(r.why,'not_configured');
  r=await callAccountAI({...eligible,uid:'shared'},{...adapters,reserveShared:undefined},opts);
  assert.equal(r.why,'service');
  assert.equal(calls.length,count);
}finally{globalThis.fetch=originalFetch;console.log=originalLog;}
console.log('account access: all policy, isolation, quota and error tests passed');
