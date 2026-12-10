// Exact canvas guard/JPG encoder from DX04L/hymn-system@30fb0aff826567eb9b6edd972136397f4fea340a
function assertChartCanvas(canvas){
 if(!canvas||!canvas.width||!canvas.height)throw Error('歌譜圖片沒有內容，請重新下載');
 const ctx=canvas.getContext('2d');
 if(!ctx)throw Error('無法讀取歌譜圖片');
 const data=ctx.getImageData(0,0,canvas.width,canvas.height).data;
 for(let i=0;i<data.length;i+=4){
  if(data[i+3]>32&&Math.min(data[i],data[i+1],data[i+2])<200)return;
 }
 throw Error('歌譜輸出為空白，請重新下載或使用一鍵列印');
}
  function chartJpeg(canvas) {
    const data = canvas.toDataURL('image/jpeg', 0.95);
    if (!/^data:image\/jpeg;base64,/.test(data)) throw new Error('JPG 編碼失敗');
    const raw = atob(data.slice(data.indexOf(',') + 1));
    if (raw.length < 4 || raw.charCodeAt(0) !== 255 || raw.charCodeAt(1) !== 216) throw new Error('JPG 檔案內容無效');
    const bytes = Uint8Array.from(raw, c => c.charCodeAt(0));
    return new Blob([bytes], { type: 'image/jpeg' });
  }

export {assertChartCanvas,chartJpeg};

// Browser adapter: takes a fresh detached page clone and the host's existing html2pdf factory.
// No DOM mutation outside the clone, no downloads or storage. All callers share the same A4 options.
export async function captureA4Page(page,html2pdf,{fontsReady,scale=2}={}){
 if(!page?.cloneNode||typeof html2pdf!=='function'||!Number.isFinite(scale)||scale<1||scale>3)throw Error('Invalid page capture request');
 await fontsReady;
 const p=page.cloneNode(true);
 p.style.margin='0';p.style.boxShadow='none';p.style.breakAfter='auto';p.style.pageBreakAfter='auto';
 const canvas=await html2pdf().set({margin:0,image:{type:'jpeg',quality:.98},html2canvas:{scale,useCORS:true,backgroundColor:'#fff',scrollX:0,scrollY:0},jsPDF:{unit:'mm',format:'a4',orientation:'portrait'},pagebreak:{mode:[]}}).from(p).toCanvas().get('canvas');
 assertChartCanvas(canvas);
 return canvas;
}
export function prepareJpgFiles(items){
 if(!Array.isArray(items)||!items.length)throw Error('沒有可下載的歌譜圖片');
 return items.map(it=>{if(typeof it?.name!=='string'||!it.name.trim()||/[\\/:*?"<>|\u0000-\u001f]/.test(it.name))throw Error('無效檔名');assertChartCanvas(it.canvas);return {blob:chartJpeg(it.canvas),name:it.name+'.jpg'};});
}
