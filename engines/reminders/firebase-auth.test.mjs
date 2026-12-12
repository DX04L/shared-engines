import assert from 'node:assert/strict'
import {resolveIdentity} from './firebase-auth.mjs'
const now=Date.now(),t=Math.floor(now/1000),entry={project:'test-firebase',uid:'u1',principal:'owner1',apiKey:'example',email:'owner@example.com',sources:['manual'],deviceSite:'lf'},env={REMINDER_IDENTITIES_JSON:JSON.stringify([entry])}
const claims={aud:entry.project,sub:entry.uid,iss:'https://securetoken.google.com/'+entry.project,iat:t-20,exp:t+1000,auth_time:t-50}
const req=c=>new Request('https://reminder.internal/reminders',{headers:{Authorization:'Bearer e30.'+Buffer.from(JSON.stringify(c)).toString('base64url')+'.fake'}})
const account={localId:'u1',email:entry.email,emailVerified:true,validSince:String(t-100)}
const fetcher=u=>async()=>Response.json({users:[u]})
assert.equal((await resolveIdentity(req(claims),env,fetcher(account),now)).principal,'owner1')
assert.equal(await resolveIdentity(req({...claims,sub:'u2'}),env,fetcher(account),now),null)
assert.equal(await resolveIdentity(req({...claims,exp:t-1}),env,fetcher(account),now),null)
assert.equal(await resolveIdentity(req(claims),env,async()=>new Response(null,{status:403}),now),null)
for(const u of [{...account,localId:'u2'},{...account,emailVerified:false},{...account,disabled:true},{...account,email:'other@example.com'},{...account,validSince:String(t-10)}])assert.equal(await resolveIdentity(req(claims),env,fetcher(u),now),null)
console.log('PASS Firebase account mapping (mock provider)')
