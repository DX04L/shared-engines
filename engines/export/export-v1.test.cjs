const test = require('node:test');
const assert = require('node:assert/strict');
const engine = require('./export.v1.js');
test('paper sizes, orientation, valid filename and proportion-preserving print fit', () => {
  assert.deepEqual(engine.paperSize('A3'),[297,420]);
  assert.deepEqual(engine.paperSize('A4',true),[297,210]);
  assert.throws(()=>engine.paperSize('bad'));
  assert.equal(engine.filename('2027/1月','jpg'),'2027-1月.jpg');
  assert.equal(engine.filename('report.pdf','pdf'),'report.pdf');
  assert.deepEqual(engine.fitSize(100,200,200,100),{fit:.5,x:0,y:0});
  assert.deepEqual(engine.fitSize(100,200,100,400),{fit:.5,x:50,y:0});
  assert.throws(()=>engine.fitSize(0,1,1,1));
});
