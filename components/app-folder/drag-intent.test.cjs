const test=require('node:test'),assert=require('node:assert/strict'),{dragIntent:f}=require('./app-folder.v1.js');
const rect={left:100,right:180,top:0,bottom:80},t=[{id:'b',rect}];
test('approach guards then stable center arms',()=>{let s=f(null,{x:84,y:40},t,0);assert.equal(s.guard,true);assert.equal(s.core,false);s=f(s,{x:140,y:40},t,100);assert.equal(f(s,{x:144,y:42},t,599).ready,false);assert.equal(f(s,{x:144,y:42},t,600).ready,true);assert.equal(f(s,{x:230,y:40},t,610).guard,false);});
test('edge allows reorder; folders easier to join',()=>{let s=f(null,{x:170,y:40},t,0);assert.equal(s.core,false);assert.equal(f(s,{x:170,y:40},t,220).guard,false);const a=[{id:'f',folder:true,rect}];s=f(null,{x:170,y:40},a,0);assert.equal(s.core,true);assert.equal(f(s,{x:170,y:40},a,400).ready,true);});
test('motion resets dwell',()=>{let s=f(null,{x:140,y:40},t,0);s=f(s,{x:155,y:40},t,480);assert.equal(f(s,{x:155,y:40},t,500).ready,false);});
