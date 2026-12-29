const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const sharp = require('sharp');
const JSZip = require('jszip');
const vendor = process.env.SR_EXPORT_VENDOR;
assert.ok(vendor,'Set SR_EXPORT_VENDOR to local copies of the four pinned CDN libraries');
(async()=>{
  const browser = await chromium.launch({
    ...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),
    headless:true,args:['--no-sandbox',...(process.env.SR_SINGLE_PROCESS?['--no-zygote','--single-process','--in-process-gpu','--use-gl=angle','--use-angle=swiftshader']:[])]
  });
  try {
    const context = await browser.newContext({viewport:{width:390,height:844}});
    await context.route('https://cdnjs.cloudflare.com/**',r=>r.fulfill({path:path.join(vendor,new URL(r.request().url()).pathname.split('/').pop()),contentType:'text/javascript'}));
    await context.route('https://cdn.jsdelivr.net/**',r=>r.fulfill({path:path.join(vendor,'docx.umd.js'),contentType:'text/javascript'}));
    const page=await context.newPage();
    await page.setContent(`<style>body{margin:0}#paper{position:absolute;left:-100000px;top:0}.clc-export-page{width:300px;height:420px;position:relative;overflow:visible;background:white}.content{position:absolute;width:600px;height:840px;transform:scale(.5);transform-origin:0 0;left:0;top:0;background:#fff}.marker{background:#ff0000;width:400px;height:100px}.bottom{position:absolute;bottom:0;background:#0000ff;width:400px;height:100px}</style><div id="paper"><div class="clc-export-page"><div class="content"><div class="marker">Page 1</div><div class="bottom">Bottom 1</div></div></div><div class="clc-export-page"><div class="content"><div class="marker">Page 2</div><div class="bottom">Bottom 2</div></div></div></div>`);
    await page.addScriptTag({path:path.join(__dirname,'export.v1.js')});
    const result=await page.evaluate(async()=>{
      const root=document.getElementById('paper');
      const pages=[...root.children].map((page,i)=>({page,content:page.firstChild,name:'test'+i}));
      const saveRecords=[];
      const opts={rootId:'paper',dpi:160,save:(blob,name)=>saveRecords.push({blob,name}),name:'test'};
      const sizes=await CLCExport.jpg(pages,opts);
      await CLCExport.pdf(pages,{...opts,paper:'A4'});
      await CLCExport.word([{type:'paragraph',text:'Export test',heading:1},{type:'table',rows:[[{text:'Merged header',columnSpan:2}],['First cell','Second cell']]}],{...opts,paper:'A4'});
      let printCalled=false;
      window.print=()=>{printCalled=document.querySelector('[data-clc-export-print]')===root;window.dispatchEvent(new Event('afterprint'))};
      await CLCExport.print(root);
      const convert=async b=>Array.from(new Uint8Array(await b.arrayBuffer()));
      return {sizes,printCalled,clean:!root.hasAttribute('data-clc-export-print'),restored:pages.every(p=>p.content.style.transform===''),files:await Promise.all(saveRecords.map(async f=>({name:f.name,bytes:await convert(f.blob)})))};
    });
    assert.ok(result.printCalled && result.clean);
    assert.deepEqual(result.sizes.map(x=>[x.width,x.height]),[[500,700],[500,700]]);
    const zipped=await JSZip.loadAsync(Buffer.from(result.files[0].bytes));
    assert.deepEqual(Object.keys(zipped.files),['test0.jpg','test1.jpg']);
    for(const f of Object.values(zipped.files)){
      const img=sharp(await f.async('nodebuffer'));
      const m=await img.metadata();assert.equal(m.format,'jpeg');assert.equal(m.width,500);assert.equal(m.height,700);
      const pixels=await img.resize(50,70).raw().toBuffer();
      const top=pixels.subarray(0,50*10*3),bottom=pixels.subarray(50*60*3);
      assert.ok(top.some((x,i)=>i%3===0&&x>180&&top[i+1]<100),'top content');
      assert.ok(bottom.some((x,i)=>i%3===2&&x>180&&bottom[i-2]<100),'bottom content');
    }
    const pdf=Buffer.from(result.files[1].bytes);assert.equal(pdf.subarray(0,4).toString(),'%PDF');
    assert.match(pdf.toString('latin1'),/\/Count 2\b/);
    const docx=await JSZip.loadAsync(Buffer.from(result.files[2].bytes));
    const xml=await docx.file('word/document.xml').async('string');
    assert.match(xml,/Export test/);assert.match(xml,/Merged header/);assert.match(xml,/First cell/);
    assert.match(xml,/<w:tbl>/);assert.match(xml,/<w:gridSpan w:val="2"/);
    console.log('PASS: shared JPG ZIP, exact pixels/top-bottom content, two-page PDF, editable DOCX table and print cleanup');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
