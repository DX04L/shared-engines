const{test}=require('node:test'),assert=require('node:assert/strict');
const{create,desktop,navigation}=require('./site-switch.v1.js');
function element(){return{children:[],style:{},dataset:{},listeners:{},appendChild(x){this.children.push(x);},addEventListener(k,f){this.listeners[k]=f;},setAttribute(k,v){this[k]=v;}}}
function fixture(){
 const doc={createElement:element,body:element(),documentElement:element(),listeners:{},addEventListener(k,f){this.listeners[k]=f;}};
 doc.defaultView={innerWidth:1000,matchMedia:()=>({matches:true}),addEventListener(){}};
 const track=element();track.ownerDocument=doc;track.clientWidth=1000;
 let loads=0;const e=create({track,sites:['dx','ya','sr'],makeFrame:()=>({id:++loads})});return{doc,track,e,loads:()=>loads};
}
test('warm station preserves identity across ten three-site rotations',()=>{
 const{e,track,loads}=fixture();e.ensure(0);e.missingNeighbors(0).forEach(i=>e.ensure(i));
 const first=e.slots.map((_,i)=>e.frame(i));
 for(let i=0;i<30;i++){const n=i%3;assert.equal(e.ensure(n),first[n]);assert.ok(e.layout(n));assert.equal(track.scrollLeft,1000);assert.equal(e.slots[n].style.order,1);}
 assert.equal(loads(),3);assert.equal(track.children.length,3);assert.ok(e.slots.every(s=>s.children.length===1));
});
test('first load only; adjacency and invalid scope',()=>{
 const{e,loads}=fixture();assert.equal(e.ensure(-1),null);assert.equal(e.frame(8),null);assert.equal(e.layout(5),false);
 assert.equal(e.adjacent(0,-1),2);assert.equal(e.adjacent(2,1),0);e.ensure(1);assert.deepEqual(e.missingNeighbors(1),[2,0]);e.ensure(1);assert.equal(loads(),1);
});
test('the active slot alone becomes visible',()=>{const{e}=fixture();const changes=[];e.layout(2,(...a)=>changes.push(a));assert.deepEqual(changes,[[0,false],[1,false],[2,true]]);});
test('desktop centered controls use one guarded request path',()=>{
 const{doc}=fixture();const calls=[];let permit=false;const d=desktop({document:doc,canSelect:()=>permit,label:o=>String(o),request:o=>calls.push(o)});
 const[left,right]=doc.body.children;assert.ok(left.style.cssText.includes('top:50%'));assert.equal(left.tabIndex,-1);left.listeners.click();assert.deepEqual(calls,[]);
 permit=true;doc.listeners.mousemove({clientX:1});assert.equal(left.tabIndex,0);assert.equal(right.tabIndex,-1);left.listeners.click();assert.deepEqual(calls,[-1]);
 let prevented=false;doc.listeners.keydown({key:'ArrowRight',target:{closest:()=>false},preventDefault(){prevented=true;}});assert.ok(prevented);assert.deepEqual(calls,[-1,1]);
 doc.listeners.keydown({key:'ArrowRight',target:{closest:()=>true},preventDefault(){throw Error('input swallowed');}});assert.deepEqual(calls,[-1,1]);permit=false;d.refresh();assert.equal(left.tabIndex,-1);
});
test('touch settling and desktop requests use the same authorized navigation path',()=>{
 const{doc,e,track}=fixture(),calls=[];let can=true,cur=0;
 track.scrollTo=({left})=>{track.scrollLeft=left;};doc.defaultView.matchMedia=()=>({matches:false});
 const nav=navigation({track,lifecycle:e,canNavigate:()=>can,current:()=>cur,select:(i,h)=>{calls.push([i,h]);cur=i;return true;}});
 assert.equal(nav.request(1),true);assert.equal(track.scrollLeft,2000);assert.equal(nav.settled(),true);assert.deepEqual(calls,[[1,false]]);
 track.scrollLeft=0;assert.equal(nav.settled(),true);assert.deepEqual(calls,[[1,false],[0,false]]);
 can=false;assert.equal(nav.request(1),false);assert.equal(nav.settled(),false);
});
