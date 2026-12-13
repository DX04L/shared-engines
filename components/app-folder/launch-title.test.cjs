const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../..');
const css=fs.readFileSync(path.join(__dirname,'app-folder.v1.css'),'utf8'),js=fs.readFileSync(path.join(__dirname,'app-folder.v1.js'),'utf8'),entries=fs.readFileSync(path.join(root,'shared/desktop/app-entries.v1.js'),'utf8');
test('folder name uses exactly twice the same app label token',()=>{assert.match(css,/font-size:calc\(2 \* var\(--clc-desk-app-label-size,12\.5px\)\)!important/);assert.doesNotMatch(css,/\.af-name\{font-size:32px!important/);});
test('actual embedded launch releases native folder before creating frame',()=>{const body=entries.slice(entries.indexOf('function showInHeader('),entries.indexOf('function applyLink('));assert.ok(body.indexOf("dispatchEvent(new Event('clc-folder-launch'))")<body.indexOf("document.createElement('iframe')"));assert.match(js,/addEventListener\("clc-folder-launch"/);});
