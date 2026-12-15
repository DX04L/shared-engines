const {test}=require('node:test');
const assert=require('node:assert/strict');
const {create}=require('./identity.v1.js');
const policy=['one@example.test','two@example.test','three@example.test'];
const trusted={a:{email:policy[0]},b:{email:policy[1]},c:{email:policy[2]},bad:{email:'other@example.test'}};
const profiles={a:{name:'Primary'},b:{name:'Other'},c:{name:'Third'},bad:{name:'Unrelated'},fake:{email:policy[0],name:'Primary'}};
test('three verified UIDs resolve to a single stable logical person without changing UID',()=>{
  const m=create(trusted,profiles,policy);
  for(const a of ['a','b','c'])for(const b of ['a','b','c'])assert.equal(m.same(a,b),true);
  assert.equal(m.key('b'),'person:owner');assert.equal(m.representative('c'),'a');
  assert.deepEqual(m.members(),['a','bad','fake']);
  assert.deepEqual(m.keysFor('b'),['a','b','c']);
});
test('editable profiles and unexpected bindings cannot establish ownership; revoked policy splits identity',()=>{
  const m=create(trusted,profiles,policy);
  assert.equal(m.same('a','fake'),false);
  assert.equal(m.same('a','bad'),false);
  assert.equal(create({},profiles,policy).same('a','b'),false);
  assert.equal(create(trusted,profiles,policy.slice(0,1)).same('a','b'),false);
  assert.equal(create(trusted,profiles,[]).same('a','b'),false);
});
test('missing profiles and missing reads fail safely and identity does not overwrite source records',()=>{
  const m=create(trusted,{b:profiles.b,bad:profiles.bad},policy);
  assert.equal(m.representative('a'),'b');
  assert.deepEqual(m.members(),['b','bad']);
  assert.equal(m.readAt('c',{}),0);
  assert.equal(m.countRead('a',20,{}),0);
  assert.equal(m.phone('a',{}),'');
  const reads={a:4,b:40,c:25,bad:21};
  assert.equal(m.readAt('a',reads),40);
  assert.equal(m.countRead('a',20,reads),1);
  assert.equal(m.countRead('bad',20,reads),1);
  assert.deepEqual(reads,{a:4,b:40,c:25,bad:21});
});
test('deduplication retains deterministic priority and ordinary-user isolation',()=>{
  const m=create(trusted,profiles,policy);
  assert.deepEqual(m.reactions({a:'a',b:'b',bad:'c'}),{'person:owner':'a','uid:bad':'c'});
  assert.equal(m.phone('c',{b:'secondary',a:'primary'}),'primary');
  assert.equal(m.phone('bad',{a:'primary'}),'');
  assert.equal(m.same('bad','bad'),true);
  assert.equal(m.same(undefined,undefined),false);
});
