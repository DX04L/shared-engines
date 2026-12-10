import {PDFDocument,PDFName,PDFDict,PDFArray,PDFRawStream,decodePDFRawStream} from 'pdf-lib';
const N=s=>PDFName.of(s), V1='hymn-document.v1.json', V2='hymn-document.v2.json';
function validate(d){
 if(!d||d.format!=='hymn-document'||d.version!==1||typeof d.source!=='string'||d.source.length>49000||!/\|.*\|/.test(d.source))throw Error('無效或不支援的 Hymn 文件');
 const l=d.layout||{};if(l.format!=='A4'||!Number.isFinite(l.fontPt)||l.fontPt<10||l.fontPt>36||!Number.isFinite(l.spacing)||l.spacing<.5||l.spacing>2.5||!Number.isInteger(d.transpose)||Math.abs(d.transpose)>11)throw Error('無效排版設定');
 const s=d.shapes||{on:false,picked:null,positions:[]};
 if(typeof s.on!=='boolean'||(s.picked!==null&&(!Array.isArray(s.picked)||s.picked.length>500||s.picked.some(x=>typeof x!=='string'||x.length>80)))||!Array.isArray(s.positions)||s.positions.length>500||s.positions.some(x=>!Array.isArray(x)||x.length!==2||typeof x[0]!=='string'||x[0].length>80||!Number.isInteger(x[1])||x[1]<0||x[1]>100))throw Error('無效指法圖設定');
 return {format:'hymn-document',version:1,source:d.source,layout:{fontPt:l.fontPt,spacing:l.spacing,format:'A4'},transpose:d.transpose,shapes:s};
}

export const validateV1=validate;
export function validateV2(d){
 if(!d||d.format!=='hymn-document'||d.version!==2||!Array.isArray(d.songs)||d.songs.length<1||d.songs.length>100)throw Error('Invalid hymn collection');
 let page=1;const ids=new Set();
 const songs=d.songs.map(s=>{
  if(typeof s.id!=='string'||!s.id||s.id.length>120||ids.has(s.id)||!Number.isInteger(s.pageCount)||s.pageCount<1||s.pageCount>200||s.firstPage!==page)throw Error('Invalid page index');
  ids.add(s.id);page+=s.pageCount;if(page>501)throw Error('Too many pages');
  const chart=validate({...s.chart,format:'hymn-document',version:1});
  return {id:s.id,firstPage:s.firstPage,pageCount:s.pageCount,chart};
 });
 const out={format:'hymn-document',version:2,songs};
 if(new TextEncoder().encode(JSON.stringify(out)).length>512000)throw Error('Attachment too large');
 return out;
}
export async function encodeHymn(pdfBytes,data){
 if(pdfBytes.length>30*1024*1024)throw Error('PDF too large');
 const doc=await PDFDocument.load(pdfBytes);const v=data?.version===1?validate(data):validateV2(data);
 const names=doc.catalog.lookupMaybe(N('Names'),PDFDict);if(names?.lookupMaybe(N('EmbeddedFiles'),PDFDict))throw Error('Use a clean PDF without embedded attachments');
 if(v.version===2&&v.songs.reduce((n,s)=>n+s.pageCount,0)!==doc.getPageCount())throw Error('PDF page count mismatch');
 const bytes=new TextEncoder().encode(JSON.stringify(v));if(bytes.length>512000)throw Error('Attachment too large');
 await doc.attach(bytes,v.version===1?V1:V2,{mimeType:'application/json',description:'Editable Hymn chart'});const out=await doc.save();if(out.length>30*1024*1024)throw Error('PDF too large');return out;
}
export async function decodeHymn(bytes){
 if(bytes.length>30*1024*1024||new TextDecoder().decode(bytes.subarray(0,5))!=='%PDF-')throw Error('Invalid PDF');
 const doc=await PDFDocument.load(bytes,{updateMetadata:false});
 const names=doc.catalog.lookupMaybe(N('Names'),PDFDict), embedded=names?.lookupMaybe(N('EmbeddedFiles'),PDFDict);
 if(!embedded)return null;
 const arr=embedded.lookupMaybe(N('Names'),PDFArray);if(!arr)return null;
 let found=null;
 for(let i=0;i+1<arr.size();i+=2){
  const name=arr.lookup(i)?.decodeText?.();if(name!==V1&&name!==V2)continue;
  if(found)throw Error('Duplicate Hymn attachment');
  const spec=arr.lookup(i+1,PDFDict),ef=spec.lookup(N('EF'),PDFDict),stream=ef.lookup(N('F'),PDFRawStream);
  const data=decodePDFRawStream(stream).decode();if(data.length>512000)throw Error('Attachment too large');
  const parsed=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(data));found=name===V1?validate(parsed):validateV2(parsed);
  if(found.version===2&&found.songs.reduce((n,s)=>n+s.pageCount,0)!==doc.getPageCount())throw Error('PDF page count mismatch');
 }
 return found;
}

/** Produce a standard raster A4 PDF from host-rendered clean JPEG pages, then attach editable data.
 * Input pages are JPEG Uint8Arrays, not file paths. Host must capture clean score pages, not markup.
 */
export async function encodeHymnFromJpegs(pages,data){
 const v=data?.version===1?validate(data):validateV2(data);
 const expected=v.version===2?v.songs.reduce((n,s)=>n+s.pageCount,0):pages?.length;
 if(!Array.isArray(pages)||!pages.length||pages.length>500||pages.length!==expected)throw Error('PDF page count mismatch');
 let total=0;const doc=await PDFDocument.create();
 for(const bytes of pages){
  if(!(bytes instanceof Uint8Array)||bytes.length<4||bytes[0]!==255||bytes[1]!==216)throw Error('Invalid JPEG page');
  total+=bytes.length;if(total>29*1024*1024)throw Error('PDF pages too large');
  const image=await doc.embedJpg(bytes);
  if(Math.abs(image.width/image.height-210/297)>.02)throw Error('JPEG must be A4 portrait');
  const page=doc.addPage([595.27559055,841.88976378]);page.drawImage(image,{x:0,y:0,width:595.27559055,height:841.88976378});
 }
 return encodeHymn(await doc.save(),v);
}
