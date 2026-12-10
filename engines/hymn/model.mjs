// Verbatim pure source functions from DX04L/hymn-system@30fb0aff826567eb9b6edd972136397f4fea340a (UI/host omitted).
const sample = [
'{title: 信心英雄}','{key: F}','{start_of_grid: Intro}',
'| F | D | Gm | C :|','{end_of_grid}','{start_of_grid: Verse}',
'| F | F | Gm | Gm |','| C | C | F | F :|','{end_of_grid}',
'{start_of_grid: Ch}','| F | F | Gm | Gm |','| Bb | Bb | F | F :|',
'| . | . | . | C/D |','{end_of_grid}','{key: G}',
'{start_of_grid: Verse}','| G | G | Am | Am |','| D | D | G | G :|','{end_of_grid}',
'{start_of_grid: Ch}','| G | G | Am | Am |','| C | C | G | G :|','{end_of_grid}'
].join('\n');
function blankChart(title='未命名歌譜'){
 const row='| . | . | . | . |';
 return ['{title: '+String(title).replace(/[{}\r\n]/g,'')+'}','{time: 4/4}','{start_of_grid: Intro}',row,'{end_of_grid}','{start_of_grid: Verse}',...Array(4).fill(row),'{end_of_grid}','{start_of_grid: Chorus}',...Array(4).fill(row),'{end_of_grid}'].join('\n');
}
// 有沒有真的輸入和弦：空白模板（全是 . ）存進雲端也算「還沒有譜」，才能再從 Drive 抓譜。
function hasChords(src){return parse(String(src||'')).rows.some(r=>r.type==='bars'&&r.bars.some(b=>measureData(b).text.split(/[\s~]+/).some(t=>/^[A-G]/.test(t)||t==='N.C.')));}
const pitch = {C:0,'C#':1,Db:1,D:2,'D#':3,Eb:3,E:4,F:5,'F#':6,Gb:6,G:7,'G#':8,Ab:8,A:9,'A#':10,Bb:10,B:11};
const flat = ['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'];
const sharp = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];
function transpose(chord,n,preferSharp=false) {
 if (!n) return chord;
 return chord.replace(/(^|\/)([A-G][#b]?)/g,(all,prefix,note)=>prefix+(preferSharp?sharp:flat)[(pitch[note]+n+120)%12]);
}
function parse(source) {
 const rows=[]; let title='未命名歌譜', grid=false;
 for(const [lineIndex,raw] of source.split(/\r?\n/).entries()){
  const line=raw.trim(); if(!line || line.startsWith('#'))continue;
  const m=line.match(/^\{([\w]+)(?::\s*(.*?))?\}$/);
  if(m){const [,tag,v='']=m;
   if(tag==='title'||tag==='t')title=v;
   else if(tag==='key')rows.push({type:'key',value:v,lineIndex});
   else if(tag==='clc_notes'){try{const cells=JSON.parse(decodeURIComponent(v));if(Array.isArray(cells)&&cells.length===4&&cells.every(x=>typeof x==='string'))rows.push({type:'notes',cells,lineIndex});}catch(_){rows.push({type:'comment',value:line,lineIndex});}}
   else if(tag==='time'||tag==='tempo')rows.push({type:tag,value:v,lineIndex});
   else if(tag==='start_of_grid'||tag==='sog'){grid=true;rows.push({type:'section',value:v,lineIndex});}
   else if(tag==='end_of_grid'||tag==='eog')grid=false;
   else if(tag==='comment'||tag==='c')rows.push({type:'comment',value:v,lineIndex});
   continue;
  }
  if(grid && /^\|/.test(line)){
   const repeat=line.endsWith(':|'); const startRepeat=line.startsWith('|:');
   const bars=line.replace(/^\|:?\s*/,'').replace(/\s*(?::\||\|)\s*$/,'').split('|').map(s=>s.trim());
   rows.push({type:'bars',bars,repeat,startRepeat,lineIndex});
  }else rows.push({type:'comment',value:line});
 }
 return {title,rows};
}
// Source-preserving editor: only replace the affected line; unknown directives/comments survive.
function patchLine(source,index,value){const lines=source.split(/\r?\n/);if(index<0||index>=lines.length)throw Error('Invalid source line');lines[index]=value;return lines.join('\n');}
function cleanText(value){return String(value).replace(/[\r\n]/g,' ').trim();}
const meters=['2/4','3/4','4/4','5/4','6/4','7/4','3/8','6/8','7/8','9/8','12/8'];
const barStyles=['single','double','final','repeatStart','repeatEnd','repeatBoth','none'];
function measureData(raw){
 let text=raw,meta=Object.create(null);
 const ending=text.match(/^([12])\.\s*/);if(ending)text=text.slice(ending[0].length);
 const tag=text.match(/^\[clc:([^\]]*)\]\s*/);
 if(tag){for(const field of tag[1].split(';')){const [k,v]=field.split('=');if(k&&v)meta[k]=v;}text=text.slice(tag[0].length);}
 return {ending:ending?.[1]||'',meta,text};
}
function encodeMeasure(d){const tags=Object.entries(d.meta).filter(([k,v])=>v).map(([k,v])=>k+'='+v).join(';');return (d.ending?d.ending+'. ':'')+(tags?'[clc:'+tags+'] ':'')+(d.text||'.');}
function meterCount(m){return meters.includes(m)?Number(m.split('/')[0]):0;}
function beatData(text,meter){const n=meterCount(meter),tokens=text.trim().split(/\s+/).filter(Boolean);if(!n)return {slots:[],legacy:true};
 if(text.includes('~')){const slots=text.split('~').map(x=>x.trim());return {slots,legacy:slots.length!==n};}
 if(tokens.length<=1)return {slots:[tokens[0]||'.',...Array(n-1).fill('.')],legacy:false};
 return {slots:tokens,legacy:true};
}
function changeMeasure(source,index,measure,fn){const row=parse(source).rows.find(r=>r.type==='bars'&&r.lineIndex===index);if(!row||measure<0||measure>=row.bars.length)throw Error('Invalid measure');const bars=row.bars.slice();bars[measure]=encodeMeasure(fn(measureData(bars[measure])));return patchLine(source,index,barLine(row,bars));}
function setBoundary(source,index,measure,side,meter,style){if(meter&&meter!=='hidden'&&!meters.includes(meter))throw Error('拍號無效');if(!barStyles.includes(style))throw Error('小節線無效');return changeMeasure(source,index,measure,d=>{if(side==='left'){if(meter==='hidden'){d.meta.hideTime='1';}else{delete d.meta.hideTime;if(meter)d.meta.time=meter;else delete d.meta.time;}}d.meta[side]=style;return d;});}
function setBeat(source,index,measure,meter,beat,value){const n=meterCount(meter);if(!n||beat<0||beat>=n)throw Error('拍子位置無效');const v=normalizeChord(cleanText(value));if(/[|~]/.test(v))throw Error('不可輸入小節或拍子分隔符號');return changeMeasure(source,index,measure,d=>{const b=beatData(d.text,meter);if(b.legacy)throw Error('請先確認舊譜的拍子位置');b.slots[beat]=v||'.';d.text=b.slots.join(' ~ ');return d;});}
function normalizeChord(value){return String(value).normalize('NFKC').replace(/♭/g,'b').replace(/♯/g,'#').replace(/♮/g,'').replace(/Δ/g,'maj').replace(/ø/g,'m7b5').replace(/°/g,'dim').replace(/−/g,'-').replace(/(^|[\s~])([a-g])/g,(_,sep,c)=>sep+c.toUpperCase()).replace(/\/([a-g])(?=[#b\s~]|$)/g,(_,c)=>'/'+c.toUpperCase()).replace(/\b([A-G][#b]?)(MAJ|Maj|MIN|Min|DIM|Dim|AUG|Aug|SUS|Sus|ADD|Add|ALT|Alt|NO|No)(?=[0-9(#b+-]|$)/g,(_,root,q)=>root+q.toLowerCase());}
function chordParts(value){const text=normalizeChord(value),m=text.match(/^([A-G])([#b]?)([^/\s]*)(?:\/([A-G])([#b]?))?$/);if(!m||! /^(?:(?:maj|min|m|M|dim|aug|sus|add|no|alt|[0-9+#b()-])*)$/.test(m[3]))return null;const q=m[3].match(/^(min|m)(?!aj)/);return {root:m[1],acc:m[2],quality:q?'m':'',extension:q?m[3].slice(q[0].length):m[3],bass:m[4]||'',bassAcc:m[5]||''};}
function shiftText(value,n,preferSharp=false){if(!n)return value;return String(value).split(/(\s+)/).map(t=>chordParts(t)?transpose(normalizeChord(t),n,preferSharp):t).join('');}
function chordIssue(chord,key){chord=normalizeChord(chord).trim();if(!chord||/^(?:N\.?C\.?|%|\.|-+|—+)$/i.test(chord))return null;const m=chord.match(/^([A-G][#b]?)(?:(?:maj|min|m|M|dim|aug|sus|add|no|alt|[0-9+#b°øΔ()-])*)(?:\/[A-G][#b]?)?$/);if(!m)return {kind:'syntax',message:'無法辨識和弦記法：'+chord+'；請核對原譜'};const root=normalizeChord(key||'').match(/^([A-G][#b]?)(m?)$/);if(!root||!(root[1] in pitch)||!(m[1] in pitch))return null;const scale=root[2]?[0,2,3,5,7,8,10]:[0,2,4,5,7,9,11];return scale.includes((pitch[m[1]]-pitch[root[1]]+12)%12)?null:{kind:'harmony',message:chord+' 的根音不在 '+key+' 的自然音階；可能是正常借用和弦，並非錯誤'};}
function chordWarning(chord,key){return chordIssue(chord,key)?.message||'';}
function chordIssues(text,key){return String(text).split(/\s+/).map(t=>chordIssue(t,key)).filter(Boolean);}
function fitChordFont(size,actual,available){return actual>available&&available>0?size*available/actual:size;}
function barLine(row,bars){return (row.startRepeat?'|: ':'| ')+bars.join(' | ')+(row.repeat?' :|':' |');}
function editMeasure(source,index,measure,value,operation='edit'){
 const row=parse(source).rows.find(r=>r.type==='bars'&&r.lineIndex===index);
 if(!row||measure<0||measure>=row.bars.length)throw Error('Invalid measure');
 const bars=row.bars.slice();
 if(operation==='insert')bars.splice(measure+1,0,'.');
 else if(operation==='delete'){if(bars.length===1)throw Error('至少保留一個小節');bars.splice(measure,1);}
 else if(operation==='duplicate')bars.splice(measure+1,0,bars[measure]);
 else {const v=cleanText(value);if(v.includes('|'))throw Error('請勿在小節內輸入小節分隔線 |');const d=measureData(bars[measure]);d.text=v||'.';bars[measure]=encodeMeasure(d);}
 return patchLine(source,index,barLine(row,bars));
}
function editTag(source,index,tag,value){const v=cleanText(value);if(/[{}]/.test(v))throw Error('名稱不可包含大括號');return patchLine(source,index,'{'+tag+': '+v+'}');}
function appendSection(source,name){const v=cleanText(name);if(!v||/[{}]/.test(v))throw Error('段落名稱不正確');return source.trimEnd()+'\n{start_of_grid: '+v+'}\n| . | . | . | . |\n{end_of_grid}';}
function setVolta(source,selection,number){
 if(!['','1','2','3'].includes(number))throw Error('結尾編號無效');
 const all=parse(source).rows.flatMap(r=>r.type==='bars'?r.bars.map((_,measure)=>({line:r.lineIndex,measure})):[]);
 const keys=new Set(selection.map(t=>t.line+':'+t.measure));const indexes=all.map((t,i)=>keys.has(t.line+':'+t.measure)?i:-1).filter(i=>i>=0);
 if(!indexes.length||indexes[indexes.length-1]-indexes[0]+1!==indexes.length)throw Error('請選取連續小節');
 let next=source;for(const i of indexes){const t=all[i];next=changeMeasure(next,t.line,t.measure,d=>{d.ending='';d.meta.volta=number||'off';return d;});}return next;
}
function voltaRuns(bars){const runs=[];for(let i=0;i<bars.length;i++){const d=measureData(bars[i]),v=d.meta.volta;if(!v||v==='off'){if(!v&&d.ending)runs.push({start:i,end:i,number:d.ending});continue;}const last=runs[runs.length-1];if(last&&last.number===v&&last.end===i-1&&last.explicit)last.end=i;else runs.push({start:i,end:i,number:v,explicit:true});}return runs;}
function deleteMeasure(source,line,measure){
 const r=parse(source).rows.find(x=>x.lineIndex===line&&x.type==='bars');if(!r||measure<0||measure>=r.bars.length)throw Error('小節不存在');
 const bars=r.bars.slice();bars.splice(measure,1);if(!bars.length)return rowOperation(source,line,measure,'delete');
 return patchLine(source,line,barLine(r,bars));
}
function rowOperation(source,line,measure,op){
 const lines=source.split(/\r?\n/),r=parse(source).rows.find(x=>x.lineIndex===line&&['bars','notes'].includes(x.type));
 if(!r)throw Error('請先選取小節');
 if(r.type==='notes'){if(op.startsWith('line:'))lines.splice(line+1,0,op.slice(5));else if(op==='notes'||op==='duplicate')lines.splice(line+1,0,op==='notes'?notesLine(['','','','']):lines[line]);else if(op==='delete')lines.splice(line,1);else if(op==='insert')lines.splice(line+1,0,'| . | . | . | . |');return lines.join('\n');}
 const offset=Math.floor(measure/4)*4,chunk=r.bars.slice(offset,offset+4);
 if(!chunk.length)throw Error('小節不存在');
 const pieces=[];for(let i=0;i<r.bars.length;i+=4)pieces.push(barLine({startRepeat:i===0&&r.startRepeat,repeat:i+4>=r.bars.length&&r.repeat},r.bars.slice(i,i+4)));
 const index=offset/4;
 if(op==='insert')pieces.splice(index+1,0,'| . | . | . | . |');
 else if(op==='duplicate')pieces.splice(index+1,0,pieces[index]);
 else if(op==='delete')pieces.splice(index,1);
 else if(op==='notes')pieces.splice(index+1,0,notesLine(['','','','']));
 else if(op.startsWith('line:'))pieces.splice(index+1,0,op.slice(5));
 else throw Error('未知操作');
 lines.splice(line,1,...pieces);return lines.join('\n');
}
function notesLine(cells){return '{clc_notes: '+encodeURIComponent(JSON.stringify(cells))+'}';}
function setNote(source,line,index,value){const r=parse(source).rows.find(x=>x.type==='notes'&&x.lineIndex===line);if(!r||index<0||index>3)throw Error('備註不存在');const cells=r.cells.slice();cells[index]=String(value).slice(0,1000);return patchLine(source,line,notesLine(cells));}
function insertSectionAfter(source,line,name){
 const v=cleanText(name);if(!v||/[{}]/.test(v))throw Error('段落名稱不正確');
 const lines=source.split(/\r?\n/);let i=line;while(i<lines.length&&!/^\s*\{(?:end_of_grid|eog)\}/.test(lines[i]))i++;
 if(i>=lines.length)return appendSection(source,name);
 lines.splice(i+1,0,'{start_of_grid: '+v+'}','| . | . | . | . |','{end_of_grid}');return lines.join('\n');
}
function addBlock(source,name,line,measure){
 if(name!=='轉調')return appendSection(source,name);
 // A modulation after the last existing measure is a standalone key directive.
 return source.trimEnd()+'\n{key: }';
}
function setMeta(source,tag,value){const v=cleanText(value);if(/[{}]/.test(v))throw Error('內容不可包含大括號');const lines=source.split(/\r?\n/);const firstBar=lines.findIndex(l=>/^\s*\|/.test(l));const limit=firstBar<0?lines.length:firstBar;const index=lines.findIndex((l,i)=>i<limit&&new RegExp('^\\s*\\{'+tag+'(?:\\s*:|\\s*\\})').test(l));if(index>=0){if(v)lines[index]='{'+tag+': '+v+'}';else lines.splice(index,1);}else if(v){const title=lines.findIndex(l=>/^\s*\{(?:title|t):/.test(l));lines.splice(title+1,0,'{'+tag+': '+v+'}');}return lines.join('\n');}
function bpmValue(value){const v=String(value??'').trim().replace(/[–—～~]/g,'-').replace(/\s+/g,'');if(!/^\d{1,3}(?:-\d{1,3})?$/.test(v))throw Error('BPM 必須為正整數或速度區間');const n=v.split('-').map(Number);if(n.some(x=>x<=0)||n.length===2&&n[1]<n[0])throw Error('BPM 區間無效');return n.join('-');}
function patchHeaderBpm(src,value){const v=bpmValue(value);const parsed=parse(src),bar=parsed.rows.find(r=>r.type==='bars');if(!bar)throw Error('既有和弦譜無小節');const lines=src.split(/(\r?\n)/);const first=parsed.rows.find(r=>r.type==='tempo'&&r.lineIndex<bar.lineIndex);if(first){if(first.value===v)return src;lines[first.lineIndex*2]=lines[first.lineIndex*2].replace(/^\s*\{tempo(?::.*)?\}\s*$/,'{tempo: '+v+'}');return lines.join('');}const title=lines.findIndex((l,i)=>i%2===0&&/^\s*\{(?:title|t):/.test(l));if(title<0)throw Error('既有歌譜缺少標題');const key=parsed.rows.find(r=>r.type==='key'&&r.lineIndex<bar.lineIndex);const at=key?key.lineIndex*2:title;const nl=lines[at+1]||'\n';lines[at]+=(nl+'{tempo: '+v+'}');return lines.join('');}

// Candidate explicit position contract: preserve original source lines, repeat boundaries and unknown directives.
// A selected rendered row corresponds to a four-measure chunk. No automatic changes to existing rowOperation.
function insertAt(source,position,kind,value=''){
 const nl=source.includes('\r\n')?'\r\n':'\n', lines=source.split(/\r?\n/),rows=parse(source).rows;
 if(!['four','notes','comment','key','section'].includes(kind))throw Error('Unknown insertion kind');
 const row=rows.find(r=>r.type==='bars'&&r.lineIndex===position?.line);
 if(!row||!Number.isInteger(position.measure)||position.measure<0||position.measure>=row.bars.length||!['before','after'].includes(position.side))throw Error('Invalid insertion position');
 const name=cleanText(value);if(/[{}]/.test(name)||kind==='section'&&!name)throw Error('Invalid directive');
 const offset=Math.floor(position.measure/4)*4,cut=position.side==='before'?offset:Math.min(row.bars.length,offset+4);
 const left=row.bars.slice(0,cut),right=row.bars.slice(cut),pieces=[];
 if(left.length)pieces.push(barLine({startRepeat:row.startRepeat,repeat:!right.length&&row.repeat},left));
 if(kind==='section'){
  // Split the active grid at the selected boundary; the new section applies to following material.
  pieces.push('{end_of_grid}','{start_of_grid: '+name+'}','| . | . | . | . |');
 }else pieces.push(kind==='four'?'| . | . | . | . |':kind==='notes'?notesLine(['','','','']):'{'+kind+': '+name+'}');
 if(right.length)pieces.push(barLine({startRepeat:!left.length&&row.startRepeat,repeat:row.repeat},right));
 lines.splice(row.lineIndex,1,...pieces);return lines.join(nl);
}

export {hasChords,insertSectionAfter,sample,blankChart,parse,transpose,editMeasure,editTag,appendSection,setMeta,measureData,beatData,setBoundary,setBeat,changeMeasure,chordWarning,normalizeChord,chordParts,shiftText,rowOperation,notesLine,setNote,addBlock,deleteMeasure,setVolta,voltaRuns,bpmValue,patchHeaderBpm,chordIssue,chordIssues,fitChordFont,insertAt};
