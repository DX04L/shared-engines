// node components/ai-gateway/ai-gateway.test.mjs
import assert from 'node:assert/strict';
import { callAI, isAIConfigured } from './ai-gateway.v1.js';
const real = globalThis.fetch; let q = [], seen = [];
const resp = (o, s = 200) => new Response(JSON.stringify(o), { status: s });
const gem = t => resp({ candidates: [{ content: { parts: [{ thought: true, text: '想' }, { text: t }] } }], usageMetadata: { promptTokenCount: 3, candidatesTokenCount: 4 } });
globalThis.fetch = async (u, init) => { seen.push({ u: String(u), b: JSON.parse(init.body), k: init.headers['x-goog-api-key'] }); const n = q.shift(); if (n === 'abort') { const e = new Error('a'); e.name = 'AbortError'; throw e; } if (n === 'boom') throw new Error('net'); return n; };
const E = { GEMINI_API_KEY: 'KEY' };
// 設定檢查
assert.equal(isAIConfigured({}), false); assert.equal(isAIConfigured(E), true); assert.equal(isAIConfigured({ ...E, AI_PROVIDER: 'x' }), false);
let r = await callAI({}, { models: ['m'] }); assert.deepEqual([r.ok, r.why], [false, 'not_configured']);
r = await callAI({ ...E, AI_PROVIDER: 'nope' }, { models: ['m'] }); assert.equal(r.why, 'provider');
// 成功：略過 thought、帶金鑰、轉成 Gemini 格式、記用量
q = [gem('{"a":1}')]; seen = [];
r = await callAI(E, { task: 't', system: 'S', user: 'U', json: true, temperature: .1, maxOutputTokens: 9, models: ['m1', 'm2'] });
assert.deepEqual([r.ok, r.text, r.model, r.usage], [true, '{"a":1}', 'm1', { in: 3, out: 4 }]);
assert.equal(seen[0].k, 'KEY'); assert.ok(seen[0].u.endsWith('/m1:generateContent')); assert.equal(seen[0].b.systemInstruction.parts[0].text, 'S');
assert.equal(seen[0].b.generationConfig.responseMimeType, 'application/json'); assert.equal(seen[0].b.contents[0].parts[0].text, 'U');
// 失敗代碼與換模型
q = [resp({ error: { message: 'q' } }, 429), resp({}, 403), resp({}, 404)]; r = await callAI(E, { models: ['a', 'b', 'c'] }); assert.equal(r.why, 'model'); assert.deepEqual(r.errors.map(e => e.why), ['quota', 'key', 'model']);
q = ['abort', 'boom']; r = await callAI(E, { models: ['a', 'b'] }); assert.deepEqual(r.errors.map(e => e.why), ['timeout', 'service']);
// accept：不合格就換下一個模型；有 accept 時空字串合法
q = [gem('壞'), gem('{"m":"好"}')]; r = await callAI(E, { models: ['a', 'b'], accept: t => JSON.parse(t).m }); assert.deepEqual([r.ok, r.value, r.model], [true, '好', 'b']);
q = [gem('{"m":""}')]; r = await callAI(E, { models: ['a'], accept: t => JSON.parse(t).m }); assert.deepEqual([r.ok, r.value], [true, '']);
q = [gem('')]; r = await callAI(E, { models: ['a'] }); assert.deepEqual([r.ok, r.why], [false, 'bad_output']);
// AI_MODELS 覆蓋
q = [gem('x')]; seen = []; r = await callAI({ ...E, AI_MODELS: 'z1, z2' }, { models: ['a'] }); assert.equal(r.model, 'z1');
// 語音 part
q = [gem('x')]; seen = []; await callAI(E, { models: ['a'], parts: [{ text: 'T' }, { audio: { mime: 'audio/webm', data: 'AAA' } }] }); assert.deepEqual(seen[0].b.contents[0].parts[1], { inlineData: { mimeType: 'audio/webm', data: 'AAA' } });
// 用量 KV：累計每日；KV 壞掉也不影響結果
const store = {}; const kv = { get: async k => store[k] ?? null, put: async (k, v) => { store[k] = v; } };
q = [gem('a'), resp({}, 500)]; await callAI({ ...E, AI_USAGE: kv }, { task: 'demo', models: ['a'] }); await callAI({ ...E, AI_USAGE: kv }, { task: 'demo', models: ['a'] });
const row = JSON.parse(Object.values(store)[0]); assert.deepEqual([row.calls, row.fail, row.in, row.out], [2, 1, 3, 4]); assert.ok(Object.keys(store)[0].startsWith('u:'));
q = [gem('a')]; r = await callAI({ ...E, AI_USAGE: { get: async () => { throw new Error('kv'); }, put: async () => {} } }, { models: ['a'] }); assert.equal(r.ok, true);
globalThis.fetch = real; console.log('ai-gateway ok');
