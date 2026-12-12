// Explicit account mapping: never merge two Firebase projects by email alone.
// Account API verifies the signed ID token; untrusted JWT claims only select a configured project.
export async function resolveIdentity(request,env,fetcher=fetch,now=Date.now()){
 try{
  const token=request.headers.get('Authorization')?.match(/^Bearer ([A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)$/)?.[1]
  if(!token||token.length>8192)return null
  const seg=token.split('.')[1].replace(/-/g,'+').replace(/_/g,'/')
  const claims=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(seg+'='.repeat((4-seg.length%4)%4)),c=>c.charCodeAt(0))))
  const identities=JSON.parse(env.REMINDER_IDENTITIES_JSON||'[]')
  if(!Array.isArray(identities))return null
  const matches=identities.filter(x=>x.project===claims.aud&&x.uid===claims.sub)
  if(matches.length!==1)return null
  const entry=matches[0]
  if(!/^[a-z0-9-]{3,63}$/.test(entry.project)||!/^[A-Za-z0-9_-]{1,120}$/.test(entry.principal)||typeof entry.apiKey!=='string'||!entry.apiKey||typeof entry.email!=='string'||!Array.isArray(entry.sources))return null
  const t=Math.floor(now/1000)
  if(claims.iss!=='https://securetoken.google.com/'+entry.project||!Number.isSafeInteger(claims.exp)||claims.exp<=t||!Number.isSafeInteger(claims.iat)||claims.iat>t+30||!Number.isSafeInteger(claims.auth_time)||claims.auth_time>t+30)return null
  const res=await fetcher('https://identitytoolkit.googleapis.com/v1/accounts:lookup?key='+encodeURIComponent(entry.apiKey),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({idToken:token}),redirect:'error',signal:AbortSignal.timeout(5000)})
  if(!res.ok)return null
  const users=(await res.json()).users
  if(!Array.isArray(users)||users.length!==1)return null
  const u=users[0]
  if(u.localId!==entry.uid||u.emailVerified!==true||u.disabled===true||typeof u.email!=='string'||u.email.toLowerCase()!==entry.email.toLowerCase()||!Number.isFinite(Number(u.validSince||0))||claims.auth_time<Number(u.validSince||0))return null
  return {principal:entry.principal,uid:entry.uid,project:entry.project,email:u.email.toLowerCase(),sources:entry.sources,deviceSite:entry.deviceSite||null,token}
 }catch{return null}
}
