/* Shared Offline Engine: explicit public raster-page snapshots, scope isolated.
 * No auth data, HTML or arbitrary attachment URLs. Callers must verify public content. */
(function(root){
 'use strict';
 const TTL=7*86400000,MAX=15,MAX_PAGES=20,MAX_PAGE=3*1024*1024,MAX_ITEM=10*1024*1024,MAX_TOTAL=40*1024*1024;
 function createPageSnapshotStore(scope,collection){
  const u=new URL(scope);
  if(!/^https?:$/.test(u.protocol)||u.origin!==location.origin||u.search||u.hash||!u.pathname.endsWith('/')||!/^[a-z0-9-]{1,40}$/.test(collection))throw Error('Invalid snapshot scope');
  const key=u.origin+u.pathname+':'+collection;
  let opening;
  function db(){if(!opening)opening=new Promise((resolve,reject)=>{const r=indexedDB.open('clc-offline-pages-v1',1);r.onupgradeneeded=()=>r.result.createObjectStore('collections');r.onsuccess=()=>{const d=r.result;d.onversionchange=()=>{d.close();opening=null};resolve(d)};r.onerror=()=>reject(r.error);r.onblocked=()=>reject(Error('離線資料庫被其他頁面占用'))}).catch(e=>{opening=null;throw e});return opening}
  const validPage=b=>b instanceof Blob&&b.type==='image/jpeg'&&b.size>0&&b.size<=MAX_PAGE;
  const bytes=d=>d.pages.reduce((n,b)=>n+b.size,0);
  const valid=(d,now)=>d&&typeof d.id==='string'&&/^[a-zA-Z0-9_-]{1,128}$/.test(d.id)&&typeof d.title==='string'&&d.title.trim()&&d.title.length<=200&&Number.isFinite(d.savedAt)&&d.savedAt>0&&d.savedAt<=now&&now-d.savedAt<=TTL&&Array.isArray(d.pages)&&d.pages.length>0&&d.pages.length<=MAX_PAGES&&d.pages.every(validPage)&&bytes(d)<=MAX_ITEM;
  const project=({id,title,savedAt,pages})=>({id,title,savedAt,pages});
  function clean(raw,now){const seen=new Set(),out=[];let total=0;for(const d of Array.isArray(raw)?raw:[]){if(!valid(d,now)||seen.has(d.id)||out.length>=MAX||total+bytes(d)>MAX_TOTAL)continue;seen.add(d.id);total+=bytes(d);out.push(project(d))}return out}
  async function change(fn){const d=await db();return new Promise((resolve,reject)=>{const t=d.transaction('collections','readwrite'),s=t.objectStore('collections'),r=s.get(key);let result,err;t.oncomplete=()=>resolve(result);t.onerror=t.onabort=()=>reject(err||t.error||Error('離線儲存失敗'));r.onsuccess=()=>{try{const next=fn(clean(r.result,Date.now()));result=next.result;if(next.items.length)s.put(next.items,key);else s.delete(key)}catch(e){err=e;t.abort()}}})}
  async function save(doc){const item={id:doc?.id,title:doc?.title,pages:doc?.pages,savedAt:Date.now()};if(!valid(item,item.savedAt))throw Error('譜面超過離線容量或圖片格式不支援');
   return change(all=>{const items=[item,...all.filter(d=>d.id!==item.id)];if(items.length>MAX||items.reduce((n,d)=>n+bytes(d),0)>MAX_TOTAL)throw Error('離線譜面容量已滿，請先移除舊譜');return {items,result:project(item)}})}
  return {key,save,read:()=>change(items=>({items,result:items})),remove:id=>change(all=>({items:all.filter(d=>d.id!==id)})),clear:()=>change(()=>({items:[]}))};
 }
 const api={createPageSnapshotStore,TTL,MAX,MAX_PAGES};if(typeof module!=='undefined')module.exports=api;else root.CLCOfflinePages=api;
})(typeof window!=='undefined'?window:globalThis);
