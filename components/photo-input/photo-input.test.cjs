const {test}=require('node:test');const assert=require('node:assert/strict');const {cropRect,isPhoto}=require('./photo-input.v1.js');
test('crop coordinates, reset and tiny photos',()=>{assert.deepEqual(cropRect(100,80,[10,20,30,25]),{x:10,y:16,w:60,h:44});assert.deepEqual(cropRect(1,1,[95,95,95,95]),{x:0,y:0,w:1,h:1});assert.deepEqual(cropRect(200,300,[0,0,0,0]),{x:0,y:0,w:200,h:300});});
test('image input validation',()=>{assert.ok(isPhoto({type:'image/png'}));assert.ok(isPhoto({type:'',name:'test.HEIC'}));assert.ok(!isPhoto({type:'text/plain',name:'x.png'}));});
