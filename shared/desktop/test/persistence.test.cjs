const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
for(const file of ['desk-cards.v1.js','desk-cards.app-folder.v1.js']) {
 const source=fs.readFileSync(path.join(__dirname,'..',file),'utf8');
 test(file+' preserves local edits against stale snapshots and account changes',async()=>{
  const block=source.slice(source.indexOf('    const L = o.layout'),source.indexOf('    // 開頁面（還沒登入完成）'));
  const store=new Map(), listeners={}, writes=[], applied=[];
  const o={layout:{cacheKey:(m,k)=>m+':'+k,ref:m=>({
   set:v=>new Promise((resolve,reject)=>writes.push({v,resolve,reject})),
   onSnapshot:(opts,cb,err)=>{assert.equal(opts.includeMetadataChanges,true);listeners[m]={cb,err};return ()=>{};}
  })}};
  const desk={setLayout:(m,v)=>applied.push([m,v])};
  const localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)};
  const api=new Function('o','desk','localStorage','ts','initialKey','let key=initialKey; '+block+';return {watchLayouts,saveLayout,reconnectLayouts,setKey:k=>key=k}')(o,desk,localStorage,()=>0,'A');
  const snap=(layout,fromCache=false,hasPendingWrites=false)=>({exists:layout!==null,data:()=>({layout}),metadata:{fromCache,hasPendingWrites}});
  const old={app:{x:0,y:0,w:1,h:1}},fresh={app:{x:2,y:3,w:1,h:1}};
  api.watchLayouts();const first=listeners.desktop.cb;
  first(snap(null,true));assert.equal(applied.length,0);
  first(snap(old));const n=applied.length;
  const p=api.saveLayout('desktop',fresh);
  first(snap(old));first(snap(old,true));first(snap(old,false,true));
  assert.equal(applied.length,n);assert.deepEqual(JSON.parse(store.get('desktop:A')),fresh);
  // Reload before acknowledgement: replay the dirty local record rather than a remote copy.
  api.watchLayouts();assert.deepEqual(applied.at(-1)[1],fresh);
  const second=listeners.desktop.cb;const n2=applied.length;
  second(snap(old));assert.equal(applied.length,n2);
  writes[0].resolve();await p;writes[1].resolve();await Promise.resolve();
  second(snap(old,true));assert.equal(applied.length,n2);
  second(snap(old));assert.equal(applied.length,n2,"delayed server snapshot after write acknowledgement");
  second(snap(fresh));assert.deepEqual(applied.at(-1)[1],fresh);
  const offline=api.saveLayout('phone',fresh);
  writes.at(-1).reject(new Error('offline'));await assert.rejects(offline);
  const count=writes.length;
  api.reconnectLayouts();api.reconnectLayouts();assert.equal(writes.length,count+1);
  assert.deepEqual(writes.at(-1).v.layout,fresh);
  writes.at(-1).resolve();await Promise.resolve();assert.ok(!store.has('phone:A:dirty'));
  api.setKey('B');api.watchLayouts();const n3=applied.length;
  second(snap(old));assert.equal(applied.length,n3);
 });
}
for(const file of ['desktop.v1.js','desktop.app-folder.v1.js']){
 test(file+' persists explicit drag and compact synchronously',()=>{
  const s=fs.readFileSync(path.join(__dirname,'..',file),'utf8');
  assert.match(s,/justDragged = Date\.now\(\); derived = false; if \(el\) delete temp\[el\.getAttribute\('gs-id'\)\]; queueSave\(\); flushSave\(\)/);
  assert.match(s,/compact: function \(\) \{ if \(!grid \|\| !loaded\[mode\]\) return; derived = false; grid\.compact\(\); queueSave\(\); flushSave\(\); \}/);
 });
}
test('folder anchor, member positions and dissolution survive serialization',()=>{
 const f=require('../app-folder.v1.js');
 const apply=(state,op)=>f.normalize(JSON.parse(JSON.stringify(f.change(state,op))));
 let state=apply([],{type:'create',target:'a',source:'b',id:'folder'});
 state=apply(state,{type:'position',folderId:'folder',slots:{a:5,b:0}});
 assert.equal(state[0].anchor,'a');
 assert.deepEqual(f.slotMap(state[0].members,state[0].slots),{a:5,b:0});
 assert.deepEqual(apply(state,{type:'dissolve',folderId:'folder'}),[]);
});
