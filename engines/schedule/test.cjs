const test=require('node:test'),assert=require('node:assert/strict');
const {renderSchedule,validate}=require('./render.cjs');
const sample=require('./template.json');
test('template generates isolated standalone HTML with all events and generic filters',()=>{
 const html=renderSchedule(sample);
 assert.match(html,/default-src 'none'/);
 assert.doesNotMatch(html,/<script[^>]+src=|<link[^>]+stylesheet/i);
 assert.equal((html.match(/class="event(?: pending)?"/g)||[]).length,3);
 assert.match(html,/全部 · 3 項安排/);
 assert.match(html,/data-common/);
 assert.match(html,/repeat\(3,minmax\(0,1fr\)\)/);
});
test('escapes all authored text, including script terminators and attributes',()=>{
 const plan=structuredClone(sample);
 plan.title='<script>alert(1)</script>';
 plan.days[0].events[0].task='<img src=x onerror=alert(1)>';
 plan.people[0].id='"><iframe>';
 plan.days[0].events[0].person=plan.people[0].id;
 const html=renderSchedule(plan);
 assert.doesNotMatch(html,/<script>alert|<img src=x|<iframe>/);
 assert.match(html,/&lt;script&gt;alert/);
 assert.match(html,/&lt;img src=x/);
});
test('rejects unknown person, invalid tone and duplicate IDs',()=>{
 for (const mutate of [p=>p.days[0].events[0].person='x',p=>p.people[0].tone='x',p=>p.people.push(p.people[0])]) {
  const p=structuredClone(sample); mutate(p); assert.throws(()=>validate(p));
 }
});
test('zero events and no common person are valid',()=>{
 const p=structuredClone(sample); p.people=[];p.days.forEach(d=>d.events=[]);
 const html=renderSchedule(p);
 assert.match(html,/全部 · 0 項安排/);
 assert.match(html,/<p class="empty">/);
});
test('browser interaction contract: common rows remain visible; count excludes them when filtering; print dispatches',()=>{
 const vm=require('node:vm'),fs=require('node:fs');
 const html=renderSchedule(sample);
 const buttons=[...html.matchAll(/<button type="button" aria-pressed="(true|false)" (data-all|data-person="([^"]+)")>([^<]+)<\/button>/g)].map(m=>({
  dataset:{person:m[3]},textContent:m[4],pressed:m[1],hasAttribute:k=>k==='data-all'&&m[2]==='data-all',
  setAttribute(k,v){this.pressed=v},addEventListener(k,v){this.click=v}
 }));
 const days=[...html.matchAll(/<article class="day">([\s\S]*?)<\/article>/g)].map(m=>{
  const rows=[...m[1].matchAll(/<div class="event(?: pending)?" data-person="([^"]+)"( data-common)?>/g)].map(x=>({dataset:{person:x[1]},hidden:false,hasAttribute:k=>k==='data-common'&&!!x[2]}));
  const empty={hidden:true};return {rows,empty,querySelectorAll:()=>rows,querySelector:s=>s==='.empty'?empty:rows.find(r=>r.hasAttribute('data-common'))};
 });
 const summary={};let printed=0;const print={addEventListener(k,v){this.click=v}};
 vm.runInNewContext(fs.readFileSync(require.resolve('./interaction.js'),'utf8'),{
  document:{querySelectorAll:s=>s==='#filters button'?buttons:days,getElementById:id=>id==='summary'?summary:print},
  window:{print:()=>printed++}
 });
 buttons[1].click();assert.equal(summary.textContent,'工作組 · 1 項安排（另列共同待確認事項）');
 assert.equal(days[0].rows[0].hidden,false);assert.equal(days[0].rows[1].hidden,true);
 assert.equal(days[1].rows[0].hidden,false);assert.equal(days[1].empty.hidden,false);
 buttons[0].click();assert.equal(summary.textContent,'全部 · 3 項安排');
 assert.ok(days.every(d=>d.rows.every(r=>!r.hidden)));
 print.click();assert.equal(printed,1);
});
