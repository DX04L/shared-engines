import {test} from 'node:test';import assert from 'node:assert/strict';import {chromium} from 'playwright';import {fileURLToPath} from 'node:url';
test('real Chromium overlay, pointer drawing, scale, isolated export',async()=>{const browser=await chromium.launch({headless:true});try{
 const p=await browser.newPage({viewport:{width:900,height:900}});const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.setContent('<div style="position:relative;width:300px;height:400px"><div id="paper" style="background:white;position:absolute;inset:0">ORIGINAL</div><div id="overlay" style="position:absolute;inset:0"></div></div>');
 await p.addScriptTag({path:fileURLToPath(new URL('./dist/markup.v1.js',import.meta.url))});
 await p.evaluate(()=>{window.s=SharedMarkup.createSession({pageId:'test:1',width:600,height:800});window.o=SharedMarkup.mountOverlay(document.querySelector('#overlay'),s);o.setTool('pen',{color:'#ff0000',size:12});});
 await p.mouse.move(60,60);await p.mouse.down();await p.mouse.move(150,150,{steps:12});await p.mouse.up();
 assert.equal(await p.evaluate(()=>s.list().length),1);
 const p1=await p.evaluate(()=>s.list()[0].points[0]);assert.ok(Math.abs(p1[0]-104)<3);
 const result=await p.evaluate(()=>{const base=document.createElement('canvas');base.width=600;base.height=800;const c=base.getContext('2d');c.fillStyle='white';c.fillRect(0,0,600,800);const before=base.toDataURL();const annotated=o.composite(base);return {baseUnchanged:before===base.toDataURL(),different:before!==annotated.toDataURL(),size:[annotated.width,annotated.height],paper:document.querySelector('#paper').textContent};});assert.deepEqual(result,{baseUnchanged:true,different:true,size:[600,800],paper:'ORIGINAL'});
 await p.evaluate(()=>{s.undo();s.redo();document.querySelector('#overlay').parentElement.style.width='600px';document.querySelector('#overlay').parentElement.style.height='800px';o.resize();o.setTool('pan')});
 assert.equal(await p.evaluate(()=>document.querySelector('#overlay').style.pointerEvents),'none');assert.equal(await p.evaluate(()=>s.list()[0].points[0][0]),p1[0]);await p.evaluate(()=>{o.destroy();s.dispose()});assert.deepEqual(errors,[]);
 }finally{await browser.close()}});
