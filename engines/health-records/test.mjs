// Made-up numbers only.
import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {FORMAT, KINDS, cleanNote, validRecord} from './health-records.v1.mjs';
const bp = {date: '2030-01-10', time: '08:00', sys: 111, dia: 71, pulse: null, src: 'manual'}, kg = {date: '2030-01-10', time: '07:00:00', kg: 50.5, src: 'ble'};
const rec = (kind, fields, more) => ({id: kind + ':a-1', kind, fields, at: '', deleted: false, ...more});
test('good records pass', () => { for (const r of [rec('bp', bp), rec('bp', {...bp, pulse: 60, note: 'x'}), rec('weight', kg), rec('weight', {...kg, time: null, src: 'legacy'}), rec('bp', bp, {deleted: true})]) assert.equal(validRecord(r), true); });
test('bad values, unknown fields, kinds and ids do not', () => {
  for (const x of [{sys: 60}, {sys: 300}, {sys: '111'}, {dia: 20}, {pulse: 5}, {pulse: undefined}, {time: '8:00'}, {time: '24:00'}, {date: '2030-02-31'}, {date: '<b>'}, {note: ''}, {note: ' a'}, {note: 'x'.repeat(81)}, {src: 'x'}, {arm: 'left'}]) assert.equal(KINDS.bp.valid({...bp, ...x}), false, JSON.stringify(x));
  for (const x of [{kg: 19}, {kg: null}, {kg: NaN}, {time: '07:00'}, {src: ''}]) assert.equal(KINDS.weight.valid({...kg, ...x}), false, JSON.stringify(x));
  for (const r of [null, rec('bp', null), rec('bp', []), rec('toString', bp), rec('bp', bp, {id: 'weight:a'}), rec('bp', bp, {id: 'bp:<'}), rec('bp', bp, {at: 1}), rec('bp', bp, {deleted: 0})]) assert.equal(validRecord(r), false); });
test('the same measurement has one key; a weight without a time has none', () => {
  assert.equal(KINDS.bp.key(bp), KINDS.bp.key({...bp, src: 'ble', note: 'x'})); assert.notEqual(KINDS.bp.key(bp), KINDS.bp.key({...bp, sys: 112})); assert.equal(KINDS.weight.key({...kg, time: null}), ''); });
test('notes are trimmed', () => assert.equal(cleanNote('  a \n b '), 'a b'));
// Changing what a record holds without raising FORMAT would let two different versions sync. Update both together.
test('FORMAT goes up when the fields change', () => {
  const shape = createHash('sha256').update(JSON.stringify(Object.entries(KINDS).map(([k, v]) => [k, v.fields, v.sources]))).digest('hex').slice(0, 12);
  assert.deepEqual([FORMAT, shape], [1, '52b6a8ecd900']); });
