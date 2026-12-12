// Read-only production smoke; never signs in, reads localStorage, or outputs page content.
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const sha=b=>createHash('sha256').update(b).digest('hex');
const expected=sha(await readFile(new URL('./snapshot.v1.js',import.meta.url)));
const LF='https://linfamily.pages.dev',DX='https://clc-dx04.pages.dev';
const core='/shared/snapshot/snapshot.v1.js?v=1';
const checks=[
 ...[LF+core,DX+core,LF+'/dx'+core].map(url=>({url,kind:'core',verify:b=>sha(b)===expected})),
 ...[LF+'/',DX+'/',DX+'/ya/',DX+'/sr/',DX+'/sites/',LF+'/dx/',LF+'/dx/ya/',LF+'/dx/sr/',LF+'/dx/sites/'].map(url=>({url,kind:'HTML',verify:b=>b.toString().includes('snapshot.v1.js?v=1')})),
 ...[DX+'/clc-site-enter.js?v=20261209-entry2&snapshot=1',LF+'/dx/clc-site-enter.js?v=20261209-entry2&snapshot=1'].map(url=>({url,kind:'transition',verify:b=>b.toString().includes('dx-card-20261212-1')&&b.toString().includes('CLCSnapshotEngine')}))
];
async function check(c){try{const res=await fetch(c.url,{cache:'no-store',signal:AbortSignal.timeout(12000),headers:{'Cache-Control':'no-cache'}});const b=Buffer.from(await res.arrayBuffer());return {url:c.url,kind:c.kind,status:res.status,pass:res.ok&&c.verify(b)}}catch(e){return {url:c.url,kind:c.kind,pass:false,error:e.name}}}
let rows=[];
for(let i=0;i<5;i++){rows=await Promise.all(checks.map(check));if(rows.every(r=>r.pass))break;if(i<4)await new Promise(r=>setTimeout(r,5000))}
console.log(JSON.stringify({check:'snapshot-production-read-only',expectedCoreHash:expected,passed:rows.filter(r=>r.pass).length,total:rows.length,rows},null,2));
if(rows.some(r=>!r.pass))process.exitCode=1;
