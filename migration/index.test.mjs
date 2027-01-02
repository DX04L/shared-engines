import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';

// INDEX.json is the one list of shared modules; every entry must say what it is for and point to something real.
const root=new URL('../',import.meta.url),{modules,categories}=JSON.parse(readFileSync(new URL('INDEX.json',root),'utf8'));

test('every module has a unique id, a purpose, a known category and an existing path',()=>{
  assert.equal(new Set(modules.map(m=>m.id.toLowerCase())).size,modules.length);
  const known=new Set(categories.map(c=>c.id));
  for(const m of modules){
    assert.match(m.id,/^[A-Za-z0-9-]+$/);
    assert.ok(typeof m.description==='string'&&m.description.trim(),`${m.id}: description`);
    assert.ok(known.has(m.category),`${m.id}: category`);
    assert.ok(Array.isArray(m.consumers),`${m.id}: consumers`);
    if(!m.path.startsWith('https://'))assert.ok(existsSync(new URL(m.path.split('#')[0],root)),`${m.id}: path`);
  }
});
