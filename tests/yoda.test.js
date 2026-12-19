/* yoda: the plush who hears what the quiet plushies whisper. Run: node tests/yoda.test.js. Nothing real is heard, said or spent. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { handler, _test } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const file = path.join(__dirname, '..', 'al-panel', 'yoda.json');
  const raw = fs.readFileSync(file, 'utf8');
  const entry = JSON.parse(raw).personas.yoda;
  assert.ok(!/[\u2014\u2013\u2011]/.test(raw), 'no long dashes');
  assert.ok(/WHISPER GAME/.test(entry.prompt) && /never has a secret to keep from grown-ups/.test(entry.prompt));

  assert.ok(!/Charlotte|Owen|Abigail|Tenderheart|Wish Bear/i.test(raw), 'no family details in the repository');

  const KEY = 'k-1234';
  const m = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, v); } };
  let asked = 0, sys = '', spoken = [];
  const turn = (heard, robot) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY, 'x-family': encodeURIComponent('TEST PLUSHIE NOTE') }, queryStringParameters: { robot: robot || 'yoda' }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    { env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store, saved: {}, saidStore: null, now: () => new Date('2026-12-20T15:00:00Z'), listen: async () => heard,
      ask: async (s) => { asked++; sys = s; return 'Hmm. Missed you, this one has.'; }, speak: async (t, v) => { spoken.push([t, v]); return Buffer.from([1, 0, 2, 0]); } });

  let r = await turn('my plushie wants to tell you something');
  assert.strictEqual(r.statusCode, 200);
  assert.strictEqual(spoken[0][1], 'IkOjqBJm9mcWvJ4XyuaB', 'the voice Dr. O made');
  assert.ok(sys.startsWith(entry.prompt) && /TEST PLUSHIE NOTE/.test(sys), 'the private notes reach him');

  for (const h of ["I'm scared", 'I am really hurt', 'my tummy hurts', 'he hit me', "I can't breathe", 'I hurt my finger', 'my left arm hurts', 'I got stuck']) {
    const n = asked; r = await turn(h);
    assert.strictEqual(decodeURIComponent(r.headers['X-Said']), entry.grown_up_line, h);
    assert.strictEqual(asked, n, 'no model decides it');
  }
  assert.ok(/Harry, Ron and Hermione belonged to it/.test(entry.prompt) && /Luna Lovegood belonged to it/.test(entry.prompt), 'he knows both houses');
  for (const h of ["Yoda, see Owen's Harry Potter plushie", 'my plushie is scared of the dark', 'he whispered to me', 'what did he say', "I can't hear him, Yoda", 'shh he is whispering', 'tell me a story', 'he told me he loves me', 'I cut the cake']) {
    const n = asked; r = await turn(h);
    assert.strictEqual(r.statusCode, 200, h); assert.strictEqual(asked, n + 1, h);
  }
  assert.strictEqual((await turn('Yoda, louder please')).headers['X-Do'], 'volume_up');
  assert.strictEqual((await turn('that is too loud')).headers['X-Do'], 'volume_down');
  asked = 0; await turn("Christmas Bear, I'm scared", 'christmas-bear');
  assert.strictEqual(asked, 1, 'every other robot answers as before');
  console.log('yoda: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
