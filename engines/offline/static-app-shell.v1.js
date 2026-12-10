/* Shared Offline Engine: static app shell, explicit immutable assets only. */
(function(root){
 'use strict';
 function createStaticShell(scope,manifest){
  const base=new URL(scope);if(!base.pathname.endsWith('/')||base.pathname==='/'||base.search||base.hash)throw Error('Dedicated child scope required');
  if(!manifest||! /^[a-f0-9]{64}$/.test(manifest.version)||!Array.isArray(manifest.assets)||manifest.assets.length<1||manifest.assets.length>128)throw Error('Invalid shell manifest');
  const entries=new Map();
  for(const asset of manifest.assets){
   if(!asset||! /^(?:[a-zA-Z0-9_-]+\/)*[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)+$/.test(asset.path)||! /^[a-f0-9]{64}$/.test(asset.sha256))throw Error('Invalid asset');
   const url=new URL(asset.path,base).href;if(entries.has(url))throw Error('Duplicate asset');entries.set(url,asset.sha256);
  }
  const index=new URL('index.html',base).href;if(!entries.has(index))throw Error('Missing index');
  const prefix='clc-static-shell-v1:'+base.href+':',cacheName=prefix+manifest.version;
  function lookup(request){if(request.method!=='GET')return null;const u=new URL(request.url);if(u.search||u.hash)return null;const href=u.href===base.href&&request.mode==='navigate'?index:u.href;return entries.has(href)?href:null;}
  async function checked(url,fetcher,digest){
   // Static hosting may canonicalize index.html to the directory URL. Fetch that URL directly; never follow redirects.
   const r=await fetcher(url===index?base.href:url,{method:'GET',credentials:'omit',mode:'same-origin',cache:'reload',redirect:'error'});
   if(!r.ok||r.status!==200||r.redirected||r.type==='opaque'||r.headers.get('cache-control')?.match(/(?:^|,)\s*(?:private|no-store)\b/i)||r.headers.has('set-cookie'))throw Error('Uncacheable asset');
   const bytes=await r.clone().arrayBuffer();if(await digest(bytes)!==entries.get(url))throw Error('Asset integrity mismatch');
   return r;
  }
  async function install(caches,fetcher,digest){
   // An existing complete cache may be serving a live worker; never delete it on install failure.
   const existed=(await caches.keys()).includes(cacheName),cache=await caches.open(cacheName);
   try{for(const url of entries.keys()){const prior=await cache.match(url);if(prior&&await digest(await prior.clone().arrayBuffer())===entries.get(url))continue;await cache.put(url,await checked(url,fetcher,digest));}}
   catch(e){if(!existed)await caches.delete(cacheName);throw e;}
  }
  async function activate(caches){for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==cacheName)await caches.delete(key);}
  async function respond(request,caches,fetcher,digest){const url=lookup(request);if(!url)return null;const cache=await caches.open(cacheName),hit=await cache.match(url);if(hit)return hit;const response=await checked(url,fetcher,digest);await cache.put(url,response.clone());return response;}
  return Object.freeze({cacheName,prefix,lookup,install,activate,respond});
 }
 function installStaticAppShell(manifest){
  const scope=root.registration.scope;
  if(new URL('./',root.location.href).href!==scope)throw Error('Worker must be located in its dedicated scope');
  const shell=createStaticShell(scope,manifest);
  const digest=async bytes=>Array.from(new Uint8Array(await root.crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('');
  root.addEventListener('install',event=>event.waitUntil(shell.install(root.caches,root.fetch.bind(root),digest)));
  // No skipWaiting: active tabs retain their version until they close.
  root.addEventListener('activate',event=>event.waitUntil(shell.activate(root.caches).then(()=>root.clients.claim())));
  root.addEventListener('fetch',event=>{if(shell.lookup(event.request))event.respondWith(shell.respond(event.request,root.caches,root.fetch.bind(root),digest));});
 }
 if(typeof module!=='undefined'&&module.exports)module.exports={createStaticShell};else root.installStaticAppShell=installStaticAppShell;
})(typeof self!=='undefined'?self:globalThis);
