'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { mount, transferFiles } = require('./file-input.v1.js');

const image = { name: 'paste.png', type: 'image/png', size: 20 };
const pdf = { name: 'score.PDF', type: '', size: 10 };
function event(type, properties = {}) {
  return Object.assign(new Event(type, { cancelable: true }), properties);
}

test('normalizes clipboard items and prefers the already exposed file list', () => {
  assert.deepEqual(transferFiles({ items: [
    { kind: 'string' }, { kind: 'file', getAsFile: () => null },
    { kind: 'file', getAsFile: () => image }
  ] }), [image]);
  assert.deepEqual(transferFiles({ files: [pdf], items: [] }), [pdf]);
});

test('shares validation and source attribution across picker, camera, drop and paste', () => {
  const input = Object.assign(new EventTarget(), { files: [pdf], value: 'test', multiple: true });
  const cameraInput = Object.assign(new EventTarget(), { files: [image] });
  const dropZone = new EventTarget();
  const results = [], rejections = [];
  const destroy = mount({
    input, cameraInput, dropZone, accept: '.pdf,image/*', maxBytes: 20, maxFiles: 1,
    onFiles: (...args) => results.push(args), onRejected: (...args) => rejections.push(args)
  });
  input.dispatchEvent(event('change'));
  cameraInput.dispatchEvent(event('change'));
  assert.equal(input.value, '');
  const drop = event('drop', { dataTransfer: { files: [pdf, image,
    { ...pdf, size: 21 }, { name: 'readme.txt', type: 'text/plain', size: 5 }] } });
  assert.equal(dropZone.dispatchEvent(drop), false);
  const paste = event('paste', { clipboardData: { files: [image] } });
  assert.equal(dropZone.dispatchEvent(paste), false);
  assert.deepEqual(results, [[[pdf], 'picker'], [[image], 'camera'], [[pdf], 'drop'], [[image], 'paste']]);
  assert.deepEqual(rejections[0][0].map(row => row.reason), ['count', 'size', 'type']);
  destroy();
  assert.equal(dropZone.dispatchEvent(event('paste', { clipboardData: { files: [image] } })), true);
  assert.equal(results.length, 4);
});

test('disabled intake and ordinary or editable paste preserve clipboard behavior', () => {
  const dropZone = new EventTarget();
  let enabled = false;
  mount({ dropZone, isEnabled: () => enabled, onFiles: () => assert.fail('unexpected files') });
  assert.equal(dropZone.dispatchEvent(event('paste', { clipboardData: { files: [image] } })), true);
  enabled = true;
  assert.equal(dropZone.dispatchEvent(event('paste', { clipboardData: { files: [] } })), true);
  dropZone.isContentEditable = true;
  assert.equal(dropZone.dispatchEvent(event('paste', { clipboardData: { files: [image] } })), true);
});
