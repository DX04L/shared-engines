/* 共用桌面回歸測試：每種視窗寬度各記一份排列（不要再壞掉）。
 * 規則（Henry 2026-11-30 定）：直立窄視窗、全螢幕寬視窗各自記住排列；在寬視窗調整不可以改到窄視窗的排列；
 * 沒調整過的寬度借最接近、比它窄的那份，位置照原樣（不可以照順序重排）。
 * 曾經壞過兩次：11/22 版依順序重排（看起來沒記住）→ 11/29 改成只存一份（寬視窗蓋掉直立）。改 shared/desktop/desktop.v1.js 一定要跑：
 *   node shared/desktop/test/layout-per-width.test.js      （需要 playwright；CI 會自動跑）
 *   沒網路時：GRIDSTACK_DIR=<gridstack 套件的 dist 資料夾> 改用本機 gridstack。
 */
const path = require('path'), fs = require('fs'), os = require('os');
const { chromium } = require('playwright');
const ENGINE = path.resolve(__dirname, '..', process.env.DESKTOP_ENGINE || 'desktop.v1.js'), CSS = path.resolve(__dirname, '..', 'desktop.v1.css');
const html = `<!doctype html><html><head><link rel="stylesheet" href="/style.css"><style>body{margin:0}.c{background:#ccc;height:100%}</style></head><body><div id="d"></div>
<script src="/folder.js"></script><script src="/engine.js"></script><script>
window.saved = [];
window.desk = clcDesktop(document.getElementById('d'), { cols: { desktop: 16, phone: 4 }, cell: { desktop: 104, phone: 88 }, ratio: 1.3, waitLayout: true, saveFolders:()=>{},
  saveLayout: (m, map) => { localStorage.setItem(m,JSON.stringify(map)); saved.push({mode:m, map:JSON.parse(JSON.stringify(map))}); } });
for (let i = 0; i < 5; i++) { const e = document.createElement('div'); e.textContent = 'a' + i; desk.put('a' + i, e, { type: 'app' }); }
const c = document.createElement('div'); c.className = 'c'; c.textContent = 'CARD'; desk.put('card', c, { type: 'card', w: 4, h: 3 });
for(const m of ['desktop','phone'])desk.setLayout(m,JSON.parse(localStorage.getItem(m)));
</script></body></html>`;

(async () => {
  const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'desk-')), 'index.html'); fs.writeFileSync(file, html);
  const b = await chromium.launch({executablePath:process.env.CHROMIUM_PATH}), ctx = await b.newContext({ viewport: { width: 1060, height: 900 } }), p = await ctx.newPage();
  if (process.env.GRIDSTACK_DIR) await p.context().route('https://cdn.jsdelivr.net/**', r => r.fulfill({ path: path.join(process.env.GRIDSTACK_DIR, r.request().url().split('/dist/')[1]) }));
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.context().route('http://localhost/**', r => {
    const name = new URL(r.request().url()).pathname;
    if(name==='/app')return r.fulfill({contentType:'text/html',body:'App'});
    return r.fulfill({path:name==='/folder.js'?path.resolve(__dirname,'../app-folder.v1.js'):name==='/style.css'?CSS:name==='/engine.js'?ENGINE:file});
  });
  await p.goto('http://localhost/'); await p.waitForFunction(() => document.querySelector('[gs-id=card]') && document.querySelector('[gs-id=card]').getAttribute('gs-x') != null, null, { timeout: 15000 });
  await p.waitForTimeout(500);
  const pos = () => p.evaluate(() => +desk.element('card').getAttribute('gs-x'));
  const size = async w => { await p.setViewportSize({ width: w, height: 900 }); await p.waitForTimeout(800); };
  async function drag(dx, id='card') {
    const bb = await (await p.$('[gs-id='+id+']')).boundingBox(), x = bb.x + bb.width / 2, y = bb.y + bb.height / 2;
    await p.mouse.move(x, y); await p.mouse.down();
    for (let i = 1; i <= 15; i++) { await p.mouse.move(x + dx * i / 15, y); await p.waitForTimeout(20); }
    await p.mouse.up();
  }
  const fails = [], check = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) fails.push(name); };

  check('initial render must not write',await p.evaluate(()=>saved.length===0));
  await drag(300); const narrow = await pos();                       // 窄（10 欄）排好
  const restore = async () => {
    await p.waitForFunction(()=>document.querySelector('[gs-id=card]')?.gridstackNode);
    await p.waitForTimeout(100);
  };
  check('drag moved widget',narrow>0);
  await p.reload(); await restore();
  check('immediate refresh after drag',await pos()===narrow);
  await p.goto('http://localhost/app'); await p.goBack(); await restore();
  check('back from app',await pos()===narrow);
  await size(1900); check('寬視窗沒調整過：照窄視窗的位置顯示', await pos() === narrow);
  await drag(900); const wide = await pos();
  check('寬視窗可以另外排', wide > narrow);
  await size(1060); check('回到窄視窗：還是窄視窗自己的排列', await pos() === narrow);
  await size(1900); check('再到寬視窗：還是寬視窗自己的排列', await pos() === wide);
  await size(1500); check('中間寬度沒調整過：借比它窄的那份', await pos() === narrow);
  // Pending desktop writes must be flushed before crossing the phone breakpoint.
  await size(1060);
  await p.evaluate(() => { saved.length = 0; desk.compact(); });
  await p.setViewportSize({ width: 390, height: 900 });
  await p.waitForTimeout(800);
  const transition = await p.evaluate(() => saved);
  check('切換手機前，尚未存檔的電腦排列仍寫入 desktop', transition.length > 0 && transition[0].mode === 'desktop');
  check('手機模式存檔沒有超出手機欄數的座標', transition.filter(s=>s.mode==='phone').every(s=>Object.entries(s.map).filter(([k])=>!k.startsWith('__')).every(([,v])=>v.x+v.w<=4)));
  await p.evaluate(()=>desk.compact());
  await p.reload(); await restore();
  check('phone storage independent',await p.evaluate(()=>JSON.parse(localStorage.phone).card.w<=4 && JSON.parse(localStorage.desktop).__byW[10]));
  await size(1060);
  check('切回電腦模式', await p.evaluate(() => desk.mode()) === 'desktop');
  const handle=p.locator('[gs-id=card] .ui-resizable-s');
  await p.locator('[gs-id=card]').hover();
  const box=await handle.boundingBox();
  await p.mouse.move(box.x+box.width/2,box.y+box.height/2);
  await p.mouse.down(); await p.mouse.move(box.x+box.width/2,box.y+180,{steps:15}); await p.mouse.up();
  const height=()=>p.evaluate(()=>desk.element('card').gridstackNode.h);
  const h=await height();
  await p.reload(); await restore();
  check('widget resize survives reload',h>3 && await height()===h);
  await p.evaluate(()=>desk.compact());
  const compacted=await pos();
  await p.reload(); await restore();
  check('compact survives immediate reload',await pos()===compacted);
  const appX=()=>p.evaluate(()=>desk.element('a0').gridstackNode.x);
  const original=await appX();
  await drag(530,'a0');
  const moved=await appX();
  await p.reload(); await restore();
  check('app drag survives immediate reload',moved!==original && await appX()===moved);
  if (await p.evaluate(()=>!!desk.setFolders)) {
    const folder=await p.evaluate(()=>{
      const f=clcAppFolder.change([],{type:'create',id:'folder',source:'a1',target:'a0'});
      desk.setFolders(f); return f;
    });
    check('folder hides member',await p.locator('[gs-id=a1]').count()===0);
    await p.reload(); await restore();
    await p.evaluate(f=>desk.setFolders(f),folder);
    check('restored folder retains anchor',await appX()===moved);
    await p.evaluate(()=>desk.setFolders([]));
    check('dissolve restores member without saving transient positions',
      await p.locator('[gs-id=a1]').count()===1 && await p.evaluate(()=>!saved.length));
  }
  const context=p.context(), lastCard=await pos(); await p.close();
  const reopened=await context.newPage();
  await reopened.setViewportSize({width:1060,height:900});
  await reopened.goto('http://localhost/');
  await reopened.waitForFunction(()=>document.querySelector('[gs-id=card]')?.gridstackNode);
  check('close and reopen using persistent storage',await reopened.evaluate(()=>desk.element('card').gridstackNode.x)===lastCard);
  check('沒有程式錯誤', !errs.length); errs.forEach(e => console.log('  ' + e));
  await b.close();
  if (fails.length) { console.error(fails.length + ' 項失敗'); process.exit(1); }
  console.log('全部通過');
})().catch(e => { console.error(e); process.exit(1); });
