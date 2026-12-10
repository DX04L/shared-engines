import Konva from 'konva';
import {getStroke} from 'perfect-freehand';
import {createSession,toPage} from './model.mjs';
export {createSession,toPage};
// An overlay only; never modifies the host paper, source or storage.
export function mountOverlay(container,session,{onTextRequest=()=>{},onError=console.error}={}){
  const W=session.width,H=session.height;
  const stage=new Konva.Stage({container,width:W,height:H});
  const layer=new Konva.Layer();stage.add(layer);
  let tool='pen',color='#df4141',size=3,gesture=null,dead=false;
  function shape(m){
    const common={name:m.id||'preview',listening:!!m.id};
    if(m.kind==='text')return new Konva.Text({...common,x:m.at[0],y:m.at[1],text:m.text,fontSize:m.size,fill:m.color,wrap:'none'});
    const p=m.points, a=p[0],b=p[p.length-1];
    if(m.kind==='pen'){const outline=getStroke(p,{size:m.size,simulatePressure:m.simulatePressure!==false,last:true});return new Konva.Line({...common,points:outline.flat(),closed:true,fill:m.color});}
    if(m.kind==='highlighter')return new Konva.Line({...common,points:(p.length===1?[a,a]:p).flatMap(v=>v.slice(0,2)),stroke:m.color,strokeWidth:m.size,lineCap:'round',lineJoin:'round',opacity:.30});
    const attrs={...common,stroke:m.color,strokeWidth:m.size};
    if(m.kind==='line'||m.kind==='arrow'){const C=m.kind==='arrow'?Konva.Arrow:Konva.Line;return new C({...attrs,points:[...a.slice(0,2),...b.slice(0,2)],pointerLength:m.size*4,pointerWidth:m.size*3,fill:m.color,lineCap:'round'});}
    if(m.kind==='rect')return new Konva.Rect({...attrs,x:Math.min(a[0],b[0]),y:Math.min(a[1],b[1]),width:Math.abs(b[0]-a[0]),height:Math.abs(b[1]-a[1])});
    return new Konva.Ellipse({...attrs,x:(a[0]+b[0])/2,y:(a[1]+b[1])/2,radiusX:Math.abs(b[0]-a[0])/2,radiusY:Math.abs(b[1]-a[1])/2});
  }
  function render(){if(dead)return;layer.destroyChildren();for(const m of session.list())layer.add(shape(m));if(gesture?.draft)layer.add(shape(gesture.draft));layer.batchDraw();}
  const unsubscribe=session.subscribe(render);
  function resize(){const w=container.clientWidth,h=container.clientHeight;if(!w||!h)return;stage.size({width:w,height:h});stage.scale({x:w/W,y:h/H});render();}
  const observer=new ResizeObserver(resize);observer.observe(container);
  const point=e=>{const r=stage.content.getBoundingClientRect();return [...toPage(e.clientX,e.clientY,r,W,H),e.pointerType==='pen'?Math.max(0,Math.min(1,e.pressure)):0.5]};
  function cancel(){gesture=null;render()}
  function down(e){
    if(dead||tool==='pan'||e.button!==0||!e.isPrimary||gesture)return;
    e.preventDefault();
    const p=point(e);
    if(tool==='text'){onTextRequest(p);return}
    if(tool==='eraser'){const r=stage.content.getBoundingClientRect();const hit=stage.getIntersection({x:e.clientX-r.left,y:e.clientY-r.top});if(hit?.name())session.remove(hit.name());return}
    gesture={pointer:e.pointerId,draft:{kind:tool,color,size,points:['pen','highlighter'].includes(tool)?[p]:[p,p],simulatePressure:e.pointerType!=='pen'}};
    stage.content.setPointerCapture?.(e.pointerId);render();
  }
  function move(e){if(!gesture||e.pointerId!==gesture.pointer)return;e.preventDefault();const d=gesture.draft;
    if(['pen','highlighter'].includes(d.kind)){for(const ev of (e.getCoalescedEvents?.().length?e.getCoalescedEvents():[e]))if(d.points.length<20000)d.points.push(point(ev));}else d.points[1]=point(e);render();}
  function up(e){if(!gesture||e.pointerId!==gesture.pointer)return;const d=gesture.draft;gesture=null;try{session.add(d)}catch(err){onError(err)}render();}
  const content=stage.content;
  content.addEventListener('pointerdown',down);content.addEventListener('pointermove',move);content.addEventListener('pointerup',up);content.addEventListener('pointercancel',cancel);content.addEventListener('lostpointercapture',cancel);
  const api={
    setTool(next,opts={}){if(!['pan','pen','highlighter','eraser','text','line','arrow','rect','ellipse'].includes(next))throw Error('Invalid tool');cancel();tool=next;color=opts.color??color;size=opts.size??(next==='highlighter'?18:next==='text'?16:3);content.style.touchAction=next==='pan'?'auto':'none';container.style.pointerEvents=next==='pan'?'none':'auto'},
    addText(at,text,opts={}){return session.add({kind:'text',at,text,color:opts.color??color,size:opts.size??size})},
    resize,
    // Export at canonical paper size. UI and background are deliberately excluded.
    composite(base){if(gesture)throw Error('Finish stroke before export');if(!base?.width||!base?.height)throw Error('Missing base page canvas');
      const out=document.createElement('canvas');out.width=base.width;out.height=base.height;const ctx=out.getContext('2d');ctx.drawImage(base,0,0);
      const original=stage.size(),scale=stage.scale();try{stage.size({width:W,height:H});stage.scale({x:1,y:1});layer.draw();const ink=stage.toCanvas({pixelRatio:Math.max(base.width/W,base.height/H)});ctx.drawImage(ink,0,0,out.width,out.height);}finally{stage.size(original);stage.scale(scale);render()}return out;},
    destroy(){if(dead)return;dead=true;unsubscribe();observer.disconnect();content.removeEventListener('pointerdown',down);content.removeEventListener('pointermove',move);content.removeEventListener('pointerup',up);content.removeEventListener('pointercancel',cancel);content.removeEventListener('lostpointercapture',cancel);stage.destroy();container.style.pointerEvents=''}
  };
  api.setTool('pan');resize();return Object.freeze(api);
}
