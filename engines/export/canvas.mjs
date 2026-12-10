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
