/* mayan-man: the talking statue in Dr. O's living room. Run: node tests/mayan-man.test.js. Nothing real is heard, said or spent. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { handler, _test } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const raw = fs.readFileSync(path.join(__dirname, '..', 'al-panel', 'mayan-man.json'), 'utf8');
  const file = JSON.parse(raw), entry = file.personas['mayan-man'];
  assert.ok(!/[\u2014\u2013\u2011]/.test(raw), 'no long dashes');
  assert.ok(!/plainly/i.test(raw));
  assert.ok(/Walter Bastianetto/.test(entry.prompt) && /1980/.test(entry.prompt) && /not an ancient artifact/.test(entry.prompt), 'his true story');

  const KEY = 'k-1234';
  const m = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, v); } };
  let asked = 0, sys = '', spoken = [], clock = 0;
  const kept = new Map();
  const turn = (heard) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot: 'mayan-man' }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    { env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store, saved: {}, saidStore: null, now: () => new Date(Date.parse('2026-12-21T15:00:00Z') + clock), companyStore: { get: async (k) => kept.get(k) || null, set: async (k, v) => { kept.set(k, v); } }, listen: async () => heard,
      ask: async (s) => { asked++; sys = s; return 'Gracias means thank you. Say it with me: grah-see-ahs.'; }, speak: async (t, v) => { spoken.push([t, v]); return Buffer.from([1, 0, 2, 0]); } });

  let r = await turn('Mayan Man, teach me a word or phrase in Spanish');
  assert.strictEqual(r.statusCode, 200);
  assert.ok(decodeURIComponent(r.headers['X-Said']).startsWith(entry.opening_line + ' Gracias'), 'his opening line first, word for word (Dr. O, 2026-12-22)');
  assert.ok(/taken from the ground/.test(entry.opening_line) && /hardened by fire/.test(entry.opening_line));
  assert.strictEqual(spoken[0][1], 'BeP1WuzU5zdIyyimyXay', 'the voice Dr. O chose');
  assert.ok(sys.startsWith(entry.prompt), 'he is told who he is');
  r = await turn('Mayan man tell me something about your culture');
  assert.strictEqual(r.statusCode, 200);
  assert.ok(!decodeURIComponent(r.headers['X-Said']).includes('taken from the ground'), 'not again within the same visit');
  r = await turn('In my country the indigenous people are not taught');
  assert.strictEqual(r.statusCode, 200, 'within a minute of his answer he answers without his name (Dr. O, 2026-12-22)');
  const n = asked;
  clock += 61000;
  r = await turn('what time does the store close');
  assert.strictEqual(r.statusCode, 204, 'a minute after he last spoke, quiet unless his name is said'); assert.strictEqual(asked, n);
  r = await turn("Mayan Man, I'm lost");
  assert.strictEqual(decodeURIComponent(r.headers['X-Said']), entry.grown_up_line);
  // his voice is asked for in the model that speaks Spanish
  {
    const bodies = [];
    const fetchFn = async (u, o) => { bodies.push([String(u), JSON.parse(o.body)]); return { ok: true, arrayBuffer: async () => Buffer.alloc(4000, 3) }; };
    r = await handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot: 'mayan-man' }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
      { env: { ELEVENLABS_API_KEY: 'x' }, fetchFn, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store: { get: async () => null, set: async () => {}, setJSON: async () => {} }, saved: {}, saidStore: { get: async () => null, set: async () => {} },
        companyStore: { get: async () => null, set: async () => {} }, now: () => new Date('2026-12-21T15:00:00Z'), listen: async () => 'Mayan Man, hola', ask: async () => 'Hola! Buenos dias.' });
    assert.strictEqual(r.statusCode, 200);
    assert.ok(bodies.length >= 1 && /BeP1WuzU5zdIyyimyXay/.test(bodies[0][0]));
    assert.strictEqual(bodies[0][1].model_id, 'eleven_multilingual_v2');
  }
  console.log('mayan-man: ok');
})().catch((e) => { console.error(e); process.exit(1); });
