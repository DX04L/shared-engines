const {test}=require('node:test');const assert=require('node:assert/strict');const {cropRect,fullCrop,fitCropRatio,dragCrop,boxPixels,isPhoto}=require('./photo-input.v1.js');
test('crop coordinates, reset and tiny photos',()=>{assert.deepEqual(cropRect(100,80,[10,20,30,25]),{x:10,y:16,w:60,h:44});assert.deepEqual(cropRect(1,1,[95,95,95,95]),{x:0,y:0,w:1,h:1});assert.deepEqual(cropRect(200,300,[0,0,0,0]),{x:0,y:0,w:200,h:300});});
test('image input validation',()=>{assert.ok(isPhoto({type:'image/png'}));assert.ok(isPhoto({type:'',name:'test.HEIC'}));assert.ok(!isPhoto({type:'text/plain',name:'x.png'}));});

test('LF Messenger style four-corner drag and move remain bounded',()=>{
  const k=dragCrop(fullCrop(),'nw',.2,.25);
  assert.deepEqual(k,{x:.2,y:.25,w:.8,h:.75});
  const m=dragCrop(k,'mv',1,-1);
  assert.ok(Math.abs(m.x-.2)<1e-9);assert.equal(m.y,0);
  assert.deepEqual(boxPixels(k,100,80),{x:20,y:20,w:80,h:60});
  for(const h of ['nw','ne','sw','se'])for(const dx of [-1,.3,1])for(const dy of [-1,.2,1]){
    const r=dragCrop({x:.2,y:.2,w:.6,h:.6},h,dx,dy);
    assert.ok(r.x>=0&&r.y>=0&&r.w>0&&r.h>0&&r.x+r.w<=1.000001&&r.y+r.h<=1.000001);
  }
});
test('aspect presets remain correct in photo pixels after resize',()=>{
  for(const ratio of [1,4/3,3/4]){
    const k=fitCropRatio(fullCrop(),ratio,1600,900);
    for(const handle of ['nw','ne','sw','se']){
      const r=dragCrop(k,handle,.12,.1,ratio,1600,900);
      assert.ok(Math.abs(r.w*1600/(r.h*900)-ratio)<1e-8);
      assert.ok(r.x>=0&&r.y>=0&&r.x+r.w<=1.000001&&r.y+r.h<=1.000001);
    }
  }
});
test('render uses bounded source pixel coordinates even for very small photos',()=>{
  assert.deepEqual(boxPixels(fullCrop(),1,1),{x:0,y:0,w:1,h:1});
  assert.deepEqual(boxPixels({x:.5,y:0,w:.5,h:1},600,400),{x:300,y:0,w:300,h:400});
});
