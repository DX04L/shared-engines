// Page-local canonical coordinates. Host owns identity, persistence and UI.
const copy = x => structuredClone(x);
const finite = (v,lo,hi) => typeof v==='number' && Number.isFinite(v) && v>=lo && v<=hi;
const colorOK = v => typeof v==='string' && /^#[0-9a-f]{6}$/i.test(v);
const kinds = new Set(['pen','highlighter','line','arrow','rect','ellipse','text']);
export function toPage(x,y,rect,width,height) {
  if(!(rect.width>0 && rect.height>0 && width>0 && height>0)) throw Error('Invalid page geometry');
  return [Math.max(0,Math.min(width,(x-rect.left)*width/rect.width)),Math.max(0,Math.min(height,(y-rect.top)*height/rect.height))];
}
export function createSession({pageId,width,height,historyLimit=80}={}) {
  if(typeof pageId!=='string'||!pageId||!finite(width,1,20000)||!finite(height,1,20000)||!Number.isInteger(historyLimit)||historyLimit<1||historyLimit>200) throw Error('Invalid page');
  let items=[], past=[], future=[], seq=0, disposed=false; const listeners=new Set();
  const check=()=>{if(disposed)throw Error('Session disposed')};
  const point=p=>Array.isArray(p)&&p.length===3&&finite(p[0],0,width)&&finite(p[1],0,height)&&finite(p[2],0,1);
  function normalize(raw,id){
    if(!raw||!kinds.has(raw.kind)||!colorOK(raw.color)||!finite(raw.size,.25,100))throw Error('Invalid annotation');
    const {kind,color,size}=raw;
    if(kind==='text'){
      if(!point(raw.at)||typeof raw.text!=='string'||!raw.text.trim()||raw.text.length>2000)throw Error('Invalid text');
      return {id,kind,color,size,at:copy(raw.at),text:raw.text};
    }
    if(!Array.isArray(raw.points)||raw.points.length<1||raw.points.length>20000||!raw.points.every(point)||(!['pen','highlighter'].includes(kind)&&raw.points.length!==2))throw Error('Invalid points');
    return {id,kind,color,size,points:copy(raw.points),simulatePressure:raw.simulatePressure!==false};
  }
  const emit=()=>{for(const fn of listeners)fn(copy(items))};
  const set=next=>{check();past.push(items);if(past.length>historyLimit)past.shift();items=next;future=[];emit()};
  return Object.freeze({
    pageId,width,height,
    list(){check();return copy(items)},
    add(raw){check();if(items.length>=1000)throw Error('Page annotation limit');const item=normalize(raw,'m'+(++seq));set([...items,item]);return item.id},
    remove(id){check();if(!items.some(x=>x.id===id))return false;set(items.filter(x=>x.id!==id));return true},
    clear(){check();if(items.length)set([])},
    undo(){check();if(!past.length)return false;future.push(items);items=past.pop();emit();return true},
    redo(){check();if(!future.length)return false;past.push(items);items=future.pop();emit();return true},
    subscribe(fn){check();listeners.add(fn);return ()=>listeners.delete(fn)},
    snapshot(){check();return {version:1,pageId,width,height,items:copy(items)}},
    restore(data){check();if(data?.version!==1||data.pageId!==pageId||data.width!==width||data.height!==height||!Array.isArray(data.items)||data.items.length>1000)throw Error('Incompatible annotation document');let n=seq;const next=data.items.map(x=>normalize(x,'m'+(++n)));seq=n;set(next)},
    dispose(){items=[];past=[];future=[];listeners.clear();disposed=true}
  });
}
