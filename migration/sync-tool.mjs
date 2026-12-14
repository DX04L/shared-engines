#!/usr/bin/env node
// Shared Engines 固定版本同步／校驗工具（2026-12-06，平台搬遷 M2）
// 只讀寫本機檔案，不連網、不讀 token。來源 repo 由使用者或 AI 先 git clone 到本機再傳路徑。
//
//   node migration/sync-tool.mjs check   --source ../clc-dx04            # 比對快照、來源鎖、來源 repo
//   node migration/sync-tool.mjs refresh --source ../clc-dx04 --rev <sha> [--only path ...]
//   node migration/sync-tool.mjs consumer --repo ../linfamily            # 檢查消費端 vendored 檔與其 lock 一致
//
// 退出碼：0 一致；1 有差異或錯誤。refresh 只覆寫 lock 已登錄的檔案，不新增、不刪除。
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, existsSync, copyFileSync, mkdirSync, lstatSync } from 'node:fs';
import { resolve, dirname, join, relative, isAbsolute } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const LOCK = join(ROOT, 'migration/source-lock.json');

export function blobSha(buf) {
  return createHash('sha1').update(`blob ${buf.length}\0`).update(buf).digest('hex');
}
function safeJoin(base, p) {
  if (typeof p !== 'string' || !p || isAbsolute(p) || p.split(/[\\/]/).includes('..')) throw new Error('bad path: ' + p);
  const full = join(base, p);
  if (relative(base, full).startsWith('..')) throw new Error('path escapes root: ' + p);
  return full;
}
function shaOf(base, p) {
  const f = safeJoin(base, p);
  if (!existsSync(f) || lstatSync(f).isSymbolicLink()) return null;
  return blobSha(readFileSync(f));
}
function args(argv) {
  const o = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--only') { o.only = o.only || []; while (argv[i + 1] && !argv[i + 1].startsWith('--')) o.only.push(argv[++i]); }
    else if (a.startsWith('--')) o[a.slice(2)] = argv[++i];
    else o._.push(a);
  }
  return o;
}

export function compare(lock, localRoot, sourceRoot) {
  return lock.files.map(f => ({
    path: f.path,
    lock: f.sha,
    local: shaOf(localRoot, f.path),
    source: sourceRoot ? shaOf(sourceRoot, f.path) : undefined
  }));
}

function check(o) {
  const lock = JSON.parse(readFileSync(LOCK, 'utf8'));
  const rows = compare(lock, ROOT, o.source ? resolve(o.source) : null);
  const corrupt = rows.filter(r => r.local !== r.lock);
  const drift = o.source ? rows.filter((r,i) => lock.files[i].classification !== 'canonical' && r.source !== r.lock) : [];
  console.log(`lock revision ${lock.revision}; ${rows.length} files`);
  corrupt.forEach(r => console.log(`LOCAL≠LOCK ${r.path}`));
  drift.forEach(r => console.log(`UPSTREAM DRIFT ${r.path} lock=${r.lock.slice(0, 7)} source=${r.source ? r.source.slice(0, 7) : 'missing'}`));
  if (!corrupt.length && !drift.length) console.log('OK');
  return corrupt.length || drift.length ? 1 : 0;
}

function refresh(o) {
  if (!o.source || !/^[0-9a-f]{40}$/.test(o.rev || '')) { console.error('refresh 需要 --source <dir> 與 40 碼 --rev'); return 1; }
  const src = resolve(o.source);
  const lock = JSON.parse(readFileSync(LOCK, 'utf8'));
  let changed = 0;
  for (const f of lock.files) {
    if (f.classification === 'canonical') continue;
    if (o.only && !o.only.includes(f.path)) continue;
    const s = shaOf(src, f.path);
    if (!s) { console.error('source missing ' + f.path); return 1; }
    if (s === f.sha) continue;
    const to = safeJoin(ROOT, f.path);
    mkdirSync(dirname(to), { recursive: true });
    copyFileSync(safeJoin(src, f.path), to);
    console.log(`updated ${f.path} ${f.sha.slice(0, 7)} → ${s.slice(0, 7)}`);
    f.sha = s; changed++;
  }
  if (changed) {
    lock.revision = o.rev;
    lock.refreshed = new Date().toISOString().slice(0, 10);
    writeFileSync(LOCK, JSON.stringify(lock, null, 2) + '\n');
  }
  console.log(changed ? `${changed} file(s) refreshed` : 'nothing to refresh');
  return 0;
}

function consumer(o) {
  if (!o.repo) { console.error('consumer 需要 --repo <dir>'); return 1; }
  const repo = resolve(o.repo);
  const lockFile = join(repo, 'migration/shared-engines-lock.json');
  if (!existsSync(lockFile)) { console.log('no consumer lock'); return 0; }
  const lock = JSON.parse(readFileSync(lockFile, 'utf8'));
  const bad = lock.files.filter(f => shaOf(repo, f.path) !== f.sha);
  bad.forEach(f => console.log(`VENDORED≠LOCK ${f.path}`));
  // 消費端 pin 的檔案必須存在於 Shared Engines 目前快照（若 sha 不同代表 pin 舊版，只提示不失敗）
  const lib = JSON.parse(readFileSync(LOCK, 'utf8'));
  const libMap = new Map(lib.files.map(f => [f.path, f.sha]));
  lock.files.forEach(f => {
    if (!libMap.has(f.path)) console.log(`NOT IN LIBRARY ${f.path}`);
    else if (libMap.get(f.path) !== f.sha) console.log(`OLDER PIN ${f.path} (library ${libMap.get(f.path).slice(0, 7)})`);
  });
  if (lock.desktopVersion) {
    const desktop = JSON.parse(readFileSync(join(ROOT,'INDEX.json'),'utf8')).desktopPersistence;
    const html = readFileSync(join(repo,'index.html'),'utf8');
    if (lock.desktopVersion !== desktop.version) bad.push('desktopVersion');
    for (const path of desktop.files) {
      const file = path.split('/').pop();
      const entry = lock.files.find(f => f.path === path);
      if (!entry || entry.sha !== libMap.get(path) || entry.sha !== shaOf(ROOT,path) ||
          !html.includes(file + '?v=' + entry.version)) {
        console.error('DESKTOP DRIFT ' + path);
        bad.push(path);
      }
    }
  }
  console.log(bad.length ? 'FAIL' : `OK ${lock.files.length} vendored files`);
  return bad.length ? 1 : 0;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const o = args(process.argv.slice(2));
  const cmd = { check, refresh, consumer }[o._[0]];
  process.exitCode = cmd ? cmd(o) : (console.error('用法見檔頭'), 1);
}
