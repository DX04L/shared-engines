import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,writeFileSync,rmSync,symlinkSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {validate,select,safePath,tapCounts,runSuite} from './runner.mjs';
const unit={id:'fixture',profile:'unit',level:'L1',kind:'node-test',path:'fixture.mjs',timeoutSeconds:5};
const registry={version:1,repo:'example/test',suites:[unit,{...unit,id:'browser',profile:'browser',level:'L3'}]};
test('strict registry, no duplicates or traversal',()=>{
 assert.throws(()=>validate({...registry,suites:[unit,unit]}));
 assert.throws(()=>validate({...registry,suites:[{...unit,path:'../fixture.mjs'}]}));
 assert.throws(()=>validate({...registry,suites:[{...unit,kind:'shell'}]}));
 assert.throws(()=>validate({...registry,suites:[{...unit,level:'constructor'}]}));
 assert.throws(()=>select(registry,'unknown'));assert.equal(select(registry,'all','L1').length,1);assert.equal(select(registry,'browser','L3').length,1);
});
test('TAP counts only from canonical summary',()=>{
 assert.equal(tapCounts('# tests 1\n# pass 1\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0').pass,1);
 assert.equal(tapCounts('PASS fake'),null);
});
test('isolated child environment, pass, fail, skip, timeout, symlink',()=>{
 const root=mkdtempSync(join(tmpdir(),'testing-engine-'));
 const old=process.env.TESTING_ENGINE_FAKE_SECRET;
 try{
  process.env.TESTING_ENGINE_FAKE_SECRET='never-in-child';
  const p=join(root,'fixture.mjs');
  writeFileSync(p,"import test from 'node:test';import assert from 'node:assert/strict';test('safe',()=>assert.equal(process.env.TESTING_ENGINE_FAKE_SECRET,undefined));");
  assert.equal(runSuite(root,unit).status,'passed');
  writeFileSync(p,"import test from 'node:test';test('bad',()=>{throw Error('private sample')});");
  const bad=runSuite(root,unit);assert.equal(bad.status,'failed');assert.ok(!JSON.stringify(bad).includes('private sample'));
  writeFileSync(p,"import test from 'node:test';test.skip('skip',()=>{});");
  assert.equal(runSuite(root,unit).reason,'no-passing-assertions');
  writeFileSync(p,"setInterval(()=>{},1000);");assert.equal(runSuite(root,{...unit,timeoutSeconds:1}).reason,'timeout');
  symlinkSync(import.meta.filename,join(root,'external.mjs'));assert.throws(()=>safePath(root,'external.mjs'));
  assert.equal(runSuite(root,{...unit,path:'missing.mjs'}).status,'failed');
 }finally{if(old===undefined)delete process.env.TESTING_ENGINE_FAKE_SECRET;else process.env.TESTING_ENGINE_FAKE_SECRET=old;rmSync(root,{recursive:true,force:true});}
});
