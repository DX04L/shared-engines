import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,writeFileSync,rmSync,mkdirSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {inspect} from './guard.mjs';
function fixture(t){
  const cwd=mkdtempSync(join(tmpdir(),'git-safety-'));t.after(()=>rmSync(cwd,{recursive:true,force:true}));
  const git=(...a)=>execFileSync('git',a,{cwd,encoding:'utf8',stdio:['ignore','pipe','pipe']}).trim();
  git('init','-b','main');git('config','user.email','fixture@example.invalid');git('config','user.name','Fixture');
  writeFileSync(join(cwd,'app.js'),'old');git('add','.');git('commit','-m','base');
  const base=git('rev-parse','HEAD'),baseRef='refs/remotes/origin/main';git('update-ref',baseRef,base);
  git('checkout','-b','feature/safe');
  const commit=()=>{git('add','-A');git('commit','-m','candidate');return git('rev-parse','HEAD')};
  const run=(head,over={})=>inspect({cwd,expectedRoot:cwd,base,head,branch:'feature/safe',baseRef,...over});
  return {cwd,git,base,baseRef,commit,run};
}
test('ordinary change passes and inspection does not mutate HEAD',t=>{const f=fixture(t);writeFileSync(join(f.cwd,'app.js'),'new');const h=f.commit();assert.equal(f.run(h).ok,true);assert.equal(f.git('rev-parse','HEAD'),h)});
test('protected target denied',t=>{const f=fixture(t);assert.equal(f.run(f.base,{branch:'main'}).ok,false)});
test('wrong repository or stale head denied',t=>{const f=fixture(t);writeFileSync(join(f.cwd,'app.js'),'new');const h=f.commit();assert.equal(f.run(h,{expectedRoot:tmpdir()}).ok,false);assert.equal(f.run(f.base).ok,false)});
test('dirty worktree denied',t=>{const f=fixture(t);writeFileSync(join(f.cwd,'untracked'),'x');assert.equal(f.run(f.base).ok,false)});
test('unexpected deletion requires review',t=>{const f=fixture(t);rmSync(join(f.cwd,'app.js'));const r=f.run(f.commit());assert.equal(r.ok,false);assert.equal(r.review[0].path,'app.js')});
test('secret-shaped filename denied without printing content',t=>{const f=fixture(t);writeFileSync(join(f.cwd,'.env'),'synthetic fixture only');const r=f.run(f.commit());assert.equal(r.ok,false);assert.match(r.errors.join(),/Potential secret-bearing path/);assert.doesNotMatch(JSON.stringify(r),/synthetic fixture only/)});
test('test and CI edits require independent review',t=>{const f=fixture(t);mkdirSync(join(f.cwd,'tests'));writeFileSync(join(f.cwd,'tests','test.mjs'),'fixture');const r=f.run(f.commit());assert.equal(r.ok,false);assert.equal(r.review.length,1)});
test('stale remote ref denied',t=>{const f=fixture(t);writeFileSync(join(f.cwd,'app.js'),'new');const h=f.commit();f.git('update-ref',f.baseRef,h);assert.equal(f.run(h).ok,false)});
test('divergent branch denied even if remote ref matches expected base',t=>{const f=fixture(t);writeFileSync(join(f.cwd,'app.js'),'feature');const h=f.commit();f.git('checkout','main');writeFileSync(join(f.cwd,'app.js'),'other');const newer=f.commit();f.git('update-ref',f.baseRef,newer);f.git('checkout','feature/safe');assert.equal(f.run(h,{base:newer}).ok,false)});
