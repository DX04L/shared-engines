/* Run with Playwright + GridStack 10.3.1 installed; all data are synthetic. */
const assert = require('node:assert/strict');
const path = require('node:path');
const { chromium } = require('playwright');
const base = path.resolve(__dirname, '..');
const root = path.resolve(base, '../..');
const gridstack = name => require.resolve('gridstack/dist/' + name);
const folderCss = path.join(root, 'components/app-folder/app-folder.v1.css');
const initial = {a:{x:0,y:0,w:1,h:1},b:{x:1,y:0,w:1,h:1},c:{x:2,y:0,w:1,h:1},d:{x:3,y:0,w:1,h:1}};
const folders = [{id:'f',name:'Work',color:'blue',members:['a','b'],anchor:'a'}];

async function setup(browser, touch, editable=true, layout=initial) {
  const page = await browser.newPage({viewport:{width:touch?390:850,height:700},hasTouch:touch,isMobile:touch});
  const errors=[];page.on('console',m=>{if(m.type()==='warning'||m.type()==='error') console.error(m.text());});page.on('pageerror',e=>errors.push(e.message));
  await page.setContent('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="desk" style="width:100%;max-width:600px"></div>');
  for(const file of [gridstack('gridstack.min.css'),gridstack('gridstack-extra.min.css'),path.join(base,'desktop.v1.css'),folderCss])await page.addStyleTag({path:file});
  for(const file of [gridstack('gridstack-all.js'),path.join(base,'app-folder.v1.js'),path.join(base,'desktop.app-folder.v1.js')])await page.addScriptTag({path:file});
  await page.evaluate(async ({layout,folders,editable})=>{
    window.saves=[];window.folderWrites=[];window.opens=[];
    window.desk=clcDesktop(document.querySelector('#desk'),{cols:{desktop:5,phone:4},canEdit:()=>editable,waitLayout:true,saveLayout:(m,l)=>saves.push({m,l:structuredClone(l)}),saveFolders:f=>folderWrites.push(structuredClone(f)),folderCanEdit:()=>editable});
    function tile(id){const a=document.createElement('a');a.href='#';a.innerHTML='<span data-dk-app-icon style="display:block;width:48px;height:48px;background:#def">'+id+'</span><span data-dk-app-name>'+id+'</span>';a.onclick=e=>{e.preventDefault();opens.push(id);};return a;}
    for (const id of ['a','b','c','d'])desk.put(id,tile(id),{type:'app',folderTile:()=>tile(id)});
    desk.setFolders(folders);
    desk.setLayout(desk.mode(),layout);
    await desk.ready;
  },{layout,folders,editable});
  await page.waitForSelector('.af-tile',{timeout:5000}).catch(async e=>{console.error('setup',errors,await page.locator('#desk').innerHTML());throw e;});
  await page.waitForTimeout(400);
  return {page,errors};
}
const state=page=>page.evaluate(()=>({saves,folderWrites,opens,position:{x:desk.element('a').gridstackNode.x,y:desk.element('a').gridstackNode.y},members:desk.ids(),dialog:!!document.querySelector('.af-folder-dialog[open]')}));
async function move(page, touch, targetX=1,targetY=1, sourceId='a', folderLabel=false) {
  const from=await page.locator('[gs-id="'+sourceId+'"] '+(sourceId==='a'?(folderLabel?'.af-label':'.af-mini'):'[data-dk-app-icon]')).boundingBox();
  const to=await page.evaluate(({x,y})=>{const r=document.querySelector('#desk').getBoundingClientRect(),g=document.querySelector('#desk').gridstack;return{x:r.left+(x+.5)*r.width/g.getColumn(),y:r.top+(y+.5)*g.getCellHeight()};},{x:targetX,y:targetY});
  const x=from.x+from.width/2,y=from.y+from.height/2;
  if(!touch){await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(to.x,to.y,{steps:15});await page.mouse.up();}
  else{
    const cdp=await page.context().newCDPSession(page);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await page.waitForTimeout(600);
    for(let i=1;i<=15;i++)await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+(to.x-x)*i/15,y:y+(to.y-y)*i/15}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await cdp.detach();
  }
  await page.waitForTimeout(450);
}
(async()=>{
  const browser=await chromium.launch({headless:true,args:JSON.parse(process.env.CHROMIUM_ARGS||'[]'),timeout:15000,...(process.env.CHROMIUM_EXECUTABLE?{executablePath:process.env.CHROMIUM_EXECUTABLE}:{})});
  try{
    for(const touch of [false,true]){
      const {page,errors}=await setup(browser,touch);
      const b=await state(page);assert.deepEqual(b.position,{x:0,y:0});
      await move(page,touch);
      const a=await state(page);console.log(touch?'touch':'mouse',JSON.stringify(a));
      assert.deepEqual(a.position,{x:1,y:1},'folder must move to an empty cell');
      assert.ok(a.saves.length,'explicit move persisted');assert.deepEqual(a.saves.at(-1).l.a,{x:1,y:1,w:1,h:1});
      assert.deepEqual(a.folderWrites,[],'move must not change membership');assert.deepEqual(a.saves.at(-1).l.b,initial.b,'hidden member original layout retained');
      assert.equal(a.dialog,false,'drag must not open folder');assert.deepEqual(a.members,['a','b','c','d']);
      if(touch)await page.locator('.af-tile').tap();else await page.locator('.af-tile').click();assert.equal((await state(page)).dialog,true,'normal click still opens folder');
      await page.keyboard.press('Escape');assert.equal((await state(page)).dialog,false);
      const reloaded=await setup(browser,touch,true,a.saves.at(-1).l);assert.deepEqual((await state(reloaded.page)).position,{x:1,y:1});assert.deepEqual(reloaded.errors,[]);// Keep pages open until browser closes (single-process headless runners).
      if(!touch){
        await page.locator('.af-tile').focus();await page.keyboard.press('Enter');assert.equal((await state(page)).dialog,true,'keyboard activation still works');await page.keyboard.press('Escape');
        await move(page,false,2,0,'a',true);
        const collided=await state(page);assert.deepEqual(collided.position,{x:2,y:0},'folder can occupy a cell with a normal App');
        assert.deepEqual(collided.folderWrites,[],'folder must not become a nested folder or merge');assert.equal(collided.dialog,false);
        await move(page,false,0,1,'d');
        const normal=await state(page);assert.deepEqual(normal.saves.at(-1).l.d,{x:0,y:1,w:1,h:1},'ordinary App remains draggable');
        await page.locator('.af-tile').click({button:'right'});assert.equal(await page.getByRole('menuitem',{name:'解除資料夾'}).count(),1,'folder context menu still opens');await page.keyboard.press('Escape');
      }
      assert.deepEqual(errors,[]);
    }
    const readOnly=await setup(browser,false,false);
    await move(readOnly.page,false);
    const locked=await state(readOnly.page);assert.deepEqual(locked.position,{x:0,y:0});assert.deepEqual(locked.saves,[]);assert.deepEqual(locked.folderWrites,[]);
    await readOnly.page.locator('.af-tile').click();assert.equal((await state(readOnly.page)).dialog,true);assert.deepEqual(readOnly.errors,[]);
    console.log('PASS: desktop drag, mobile long press drag, persistence/reload, collision, click/keyboard/context menu, ordinary App and read-only');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
