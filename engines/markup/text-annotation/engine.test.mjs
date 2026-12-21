import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  TEXT_MARKER_STYLES,
  TEXT_SELECTION_MENU,
  getTextMarkerColors,
  getTextSelectionMenuOrder,
  getTextSelectionMenuGrid,
  planTextAnnotationChanges,
} from './engine.mjs';

test('six marker colors, three styles, and no duplicate custom orange', () => {
  assert.deepEqual(TEXT_MARKER_STYLES, ['highlight', 'underline', 'squiggly']);
  assert.deepEqual(getTextMarkerColors(), ['red', 'yellow', 'green', 'blue', 'violet', '#fb923c']);
  assert.deepEqual(getTextMarkerColors(['#fb923c', '#123456', '#123456']),
    ['red', 'yellow', 'green', 'blue', 'violet', '#fb923c', '#123456']);
});

test('the legacy five-color toolbar can still edit a saved sixth-color mark', () => {
  assert.equal(getTextMarkerColors([], { sixColors: false }).length, 5);
  assert.ok(getTextMarkerColors([], { sixColors: false, selectedColor: '#fb923c' }).includes('#fb923c'));
});

test('QT actions and optional Read Aloud / Pinky precede extra host tools', () => {
  assert.deepEqual(getTextSelectionMenuOrder(['search', 'copy', 'translate', 'highlight'], { readAloud: true, assistant: true }),
    ['annotate', 'copy', 'tts', 'assistant', 'highlight', 'search', 'translate']);
  assert.deepEqual(getTextSelectionMenuOrder(['search', 'tts'], { readAloud: false, assistant: false }),
    ['annotate', 'copy', 'highlight', 'search']);
  assert.deepEqual(getTextSelectionMenuGrid(9), { rows: 4, columns: 2 });
  assert.equal(TEXT_SELECTION_MENU.maxWidth, 320);
});

const actions = (anchors, existing, intent) =>
  planTextAnnotationChanges(anchors, new Set(existing), intent).map(({ anchor, action }) => [anchor, action]);

test('new selection creates marks and a fully marked range toggles off', () => {
  assert.deepEqual(actions(['a', 'b'], [], 'toggle'), [['a', 'create'], ['b', 'create']]);
  assert.deepEqual(actions(['a', 'b'], ['a', 'b'], 'toggle'), [['a', 'remove'], ['b', 'remove']]);
});

test('mixed or unmappable range never erases existing marks implicitly', () => {
  assert.deepEqual(actions(['a', 'b'], ['a'], 'toggle'), [['a', 'keep'], ['b', 'create']]);
  assert.deepEqual(actions(['a', undefined], ['a'], 'toggle'), [['a', 'keep']]);
  assert.deepEqual(actions([undefined, null], [], 'toggle'), []);
});

test('recolor/restyle updates existing mark; adding note keeps it unchanged', () => {
  assert.deepEqual(actions(['a', 'b'], ['a'], 'restyle'), [['a', 'update'], ['b', 'create']]);
  assert.deepEqual(actions(['a', 'b'], ['a'], 'ensure'), [['a', 'keep'], ['b', 'create']]);
});

test('duplicate anchor is only acted on once and retains its source part index', () => {
  assert.deepEqual(planTextAnnotationChanges([undefined, 'a', 'a', 'b'], new Set(), 'toggle'), [
    { index: 1, anchor: 'a', action: 'create' }, { index: 3, anchor: 'b', action: 'create' },
  ]);
});
