// node --test auth/identity/people.test.mjs — registry, CLCPeople API and sync generator.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { mkdtempSync, writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { validate, render, transform, run, loadRegistry, dataSha } from './sync.mjs';

const require = createRequire(import.meta.url);
const P = require('./people.v1.js');
const real = loadRegistry().data;
const O = '/*' + '@identity ', E = '/*' + '@end*/';
const synth = {
  version: 1, sites: { a: 'A', b: 'B' }, siteAliases: { aa: 'a' },
  people: [
    { id: 'p1', emails: ['one@example.test', 'two@example.test'], roles: { a: 'superuser', b: 'superuser' } },
    { id: 'p2', emails: ['three@example.test'], roles: { a: 'superuser' } },
    { id: 'p3', emails: ['four@example.test'], roles: { b: 'member' } }
  ]
};

test('shipped module matches people.json and resolves every login to one person per site', () => {
  assert.equal(transform(readFileSync(new URL('./people.v1.js', import.meta.url), 'utf8'), real).found[0].changed, false);
  for (const p of real.people) {
    for (const e of p.emails) {
      assert.equal(P.personOf(e.toUpperCase() + ' '), p.id);
      for (const s of Object.keys(p.roles)) assert.equal(P.roleOf(e, s), p.roles[s]);
      for (const f of p.emails) assert.equal(P.samePerson(e, f), true);
    }
  }
  assert.equal(P.siteKey('dx04'), 'dx');
});

test('unknown, empty and unverified accounts get nothing', () => {
  for (const e of ['', null, undefined, 'stranger@example.test', 'darren710404@gmail.com.evil.test']) {
    assert.equal(P.personOf(e), null);
    assert.equal(P.isSuperuser(e, 'lf'), false);
    assert.equal(P.samePerson(e, e), false);
  }
  const any = real.people[0].emails[0];
  assert.equal(P.isSuperuser(any, 'no-such-site'), false);
  assert.equal(P.verifiedEmail({ email: any, emailVerified: false }), '');
  assert.equal(P.verifiedEmail({ email: any }), '');
  assert.equal(P.verifiedEmail({ email: ' X@Y.Test ', email_verified: true }), 'x@y.test');
  assert.equal(P.verifiedEmail({ email: any, emailVerified: true }), any);
  assert.throws(() => { P.person(real.people[0].id).emails.push('x@example.test'); });
});

test('render produces per-site lists, intersections and maps', () => {
  assert.equal(render(synth, 'superusers:a'), "['one@example.test', 'two@example.test', 'three@example.test']");
  assert.equal(render(synth, 'superusers:aa'), render(synth, 'superusers:a'));
  assert.equal(render(synth, 'superusers:b'), "['one@example.test', 'two@example.test']");
  assert.equal(render(synth, 'superusers:all'), "['one@example.test', 'two@example.test']");
  assert.equal(render(synth, 'emails:p2'), "['three@example.test']");
  assert.equal(render(synth, 'superuser-map:a,b'), "{a: ['one@example.test', 'two@example.test', 'three@example.test'], b: ['one@example.test', 'two@example.test']}");
  assert.throws(() => render(synth, 'superusers:zz'), /unknown site/);
  assert.throws(() => render(synth, 'emails:nobody'), /unknown person/);
  assert.throws(() => render(synth, 'whatever:a'), /unknown marker/);
});

test('validate rejects duplicates, uppercase, unknown sites', () => {
  const bad = f => { const d = structuredClone(synth); f(d); return () => validate(d); };
  assert.throws(bad(d => d.people[1].emails.push('one@example.test')), /twice/);
  assert.throws(bad(d => { d.people[0].emails[0] = 'One@example.test'; }), /lowercase/);
  assert.throws(bad(d => { d.people[0].roles.zz = 'superuser'; }), /unknown site/);
  assert.throws(bad(d => { d.people[2].id = 'p1'; }), /duplicate/);
  assert.throws(bad(d => { d.version = 2; }), /version/);
});

test('check detects hand edits, write repairs them and leaves other text untouched', () => {
  const repo = mkdtempSync(join(tmpdir(), 'identity-'));
  const rules = `allow read: if request.auth.token.email in ${O}superusers:b*/['one@example.test']${E};\n// other ['x']\n`;
  writeFileSync(join(repo, 'firestore.rules'), rules);
  writeFileSync(join(repo, 'a.js'), `const S = new Set(${O}superusers:a*/[\n  'one@example.test'\n]${E});`);
  writeFileSync(join(repo, 'notes.md'), `${O}superusers:a*/[]${E}`);
  const quiet = { data: synth, log: () => {} };
  const c = run('check', repo, quiet);
  assert.equal(c.markers, 2);
  assert.deepEqual(c.drift.sort(), ['a.js: superusers:a', 'firestore.rules: superusers:b']);
  run('write', repo, quiet);
  assert.equal(readFileSync(join(repo, 'firestore.rules'), 'utf8'),
    `allow read: if request.auth.token.email in ${O}superusers:b*/['one@example.test', 'two@example.test']${E};\n// other ['x']\n`);
  assert.match(readFileSync(join(repo, 'a.js'), 'utf8'), /new Set\(.*'three@example\.test'\]\/\*@end\*\/\);$/);
  assert.equal(readFileSync(join(repo, 'notes.md'), 'utf8'), `${O}superusers:a*/[]${E}`);
  assert.deepEqual(run('check', repo, quiet).drift, []);
});

test('vendored copy checks a consumer without the shared-engines checkout', async () => {
  const repo = mkdtempSync(join(tmpdir(), 'identity-consumer-'));
  mkdirSync(join(repo, 'src'));
  writeFileSync(join(repo, 'src/x.js'), `const A=${O}superusers:lf*/[]${E};`);
  run('write', repo, { vendor: 'shared/identity', log: () => {} });
  const lock = JSON.parse(readFileSync(join(repo, 'shared/identity/identity-lock.json'), 'utf8'));
  assert.equal(lock.dataSha256, dataSha(real));
  const vendored = await import(join(repo, 'shared/identity/sync.mjs'));
  assert.equal(vendored.loadRegistry(join(repo, 'shared/identity')).source, 'people.v1.js');
  const r = vendored.run('check', repo, { log: () => {} });
  assert.deepEqual(r.drift, []);
  writeFileSync(join(repo, 'src/x.js'), `const A=${O}superusers:lf*/['intruder@example.test']${E};`);
  assert.deepEqual(vendored.run('check', repo, { log: () => {} }).drift, ['src/x.js: superusers:lf']);
});
