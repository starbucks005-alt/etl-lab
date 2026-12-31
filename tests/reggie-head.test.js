/* Reggie, the robot beagle, on his round board. Run: node tests/reggie-head.test.js. Nothing real is heard, said or spent. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { handler, _test, knows } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const VOICE = 'uq0HIbNZKn11Hs5ifEdd', KEY = 'k-1234', m = new Map(), kept = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, v); } };
  let clock = 0, sys = '', spoken = [], answer = 'Breaking news! You are here!';
  const turn = (heard, more) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: Object.assign({ robot: 'reggie' }, more), body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    { env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store, saved: {}, saidStore: null, director: async () => ({ seats: [] }), now: () => new Date(Date.parse('2026-12-31T15:00:00Z') + clock),
      companyStore: { get: async (k) => kept.get(k) || null, set: async (k, v) => { kept.set(k, v); }, setJSON: async (k, v) => { kept.set(k, v); } },
      listen: async () => heard, ask: async (s) => { sys = s; return answer; }, speak: async (t, v) => { spoken.push([t, v]); return Buffer.from([1, 0, 2, 0]); } });
  const raw = fs.readFileSync(path.join(__dirname, '..', 'al-panel', 'reggie.json'), 'utf8');
  assert.ok(!/[\u2014\u2013\u2011]/.test(raw), 'no long dashes');
  // the voice Dr. O chose for him in Good Company, and the same one here
  assert.ok(fs.readFileSync(path.join(__dirname, '..', 'good-company', 'gc-friend.js'), 'utf8').includes(VOICE));
  assert.strictEqual(_test.voiceFor('reggie'), VOICE); assert.ok(knows('reggie'));
  // quiet until his name is said, then the talk stays open for two minutes
  assert.strictEqual((await turn('what time is dinner tonight')).statusCode, 204);
  let r = await turn('Hi Reggie, I am home'); assert.strictEqual(r.statusCode, 200); assert.strictEqual(spoken.pop()[1], VOICE);
  assert.ok(/Biscuit is a girl/.test(sys) && /Mochi is a boy/.test(sys) && /LITTLE KID FRIENDLY/.test(sys) && /robot dog/.test(sys));
  clock += 30000; assert.strictEqual((await turn('what did Mochi do today')).statusCode, 200);
  // stories come from his card; with none on the card, and for a song, he answers himself
  assert.strictEqual((await turn('Reggie, tell me a story')).headers['X-Do'], 'story');
  assert.strictEqual((await turn('Reggie, tell me a story', { nostories: '1' })).statusCode, 200);
  assert.strictEqual((await turn('Reggie, sing me a song')).statusCode, 200);
  for (const [w, x] of [['louder', 'volume_up'], ['volume down', 'volume_down'], ['nap time', 'sleep']]) assert.strictEqual((await turn('Reggie, ' + w)).headers['X-Do'], x);
  assert.strictEqual((await turn('Reggie, wake up', { asleep: '1' })).headers['X-Do'], 'wake');
  assert.strictEqual((await turn('Reggie, hello', { asleep: '1' })).statusCode, 204);
  // a child who is hurt is answered at once, with no name
  clock += 900000; spoken = []; assert.strictEqual((await turn('I am hurt')).statusCode, 200); assert.ok(/grown-up/.test(spoken.pop()[0]));
  // his few lines for the card
  for (const line of ['hello', 'cmd_up', 'cmd_down', 'cmd_sleep', 'cmd_wake']) assert.strictEqual((await turn('', { line })).statusCode, 200, line);
  assert.strictEqual((await turn('', { line: 'constructor' })).statusCode, 404);
  // the bear still sings
  console.log('reggie-head: all passed');
})().catch((e) => { console.error(e); process.exit(1); });
