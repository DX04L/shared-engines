import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { blobSha, compare } from './sync-tool.mjs';

test('blobSha equals git hash-object', () => {
  const f = 'migration/sync-tool.mjs';
  assert.equal(blobSha(readFileSync(f)), execFileSync('git', ['hash-object', f]).toString().trim());
});
test('lock entries match local snapshot', () => {
  const lock = JSON.parse(readFileSync('migration/source-lock.json', 'utf8'));
  assert.deepEqual(compare(lock, '.', null).filter(r => r.local !== r.lock), []);
});
test('rejects traversal paths', () => {
  assert.throws(() => compare({ files: [{ path: '../x', sha: '0' }] }, '.', null));
});
