/* Tests for netlify/functions/store-voice.js with the voice service and the counters replaced by stand-ins.
   Run: node tests/store_voice_test.js */
const Module = require('module');
const origLoad = Module._load;
Module._load = function (req, ...rest) {
  if (req === '@netlify/blobs') return { getStore() { throw new Error('no store in tests'); }, connectLambda() {} };
  return origLoad.call(this, req, ...rest);
};
const assert = require('assert');
process.env.ELEVENLABS_API_KEY = 'test-key';
const { sign, check } = require('../netlify/functions/_store-voice-sign.js');
const { handler, _internals } = require('../netlify/functions/store-voice.js');
const store = () => { const m = {}; return { async get(k) { return m[k] || null; }, async setJSON(k, v) { m[k] = v; } }; };
const ev = (b, origin) => ({ httpMethod: 'POST', headers: { origin: origin || 'https://emerging-tech-lab.com', 'x-nf-client-connection-ip': '1.2.3.4' }, body: JSON.stringify(b) });
(async () => {
  const calls = [];
  const fetchOk = async (url, o) => { calls.push([url, JSON.parse(o.body)]); return { ok: true, arrayBuffer: async () => Buffer.from('mp3') }; };
  const deps = () => ({ store: store(), fetch: fetchOk });
  for (const dog of ['reggie', 'biscuit', 'mochi']) {
    const r = await handler(ev({ persona: dog, text: 'Hello.', stamp: sign(dog, 'Hello.'), vid: 'v' }), null, deps());
    assert.strictEqual(r.statusCode, 200); assert.strictEqual(JSON.parse(r.body).audio, Buffer.from('mp3').toString('base64'));
    assert(calls.pop()[0].endsWith('/' + _internals.VOICES[dog]));
  }
  const n = calls.length;
  const no = async (b, code, origin) => assert.strictEqual((await handler(ev(b, origin), null, deps())).statusCode, code);
  await no({ persona: 'reggie', text: 'Words of my own.', stamp: 'a'.repeat(64) }, 403);
  await no({ persona: 'reggie', text: 'Words of my own.' }, 403);
  await no({ persona: 'reggie', text: 'Changed.', stamp: sign('reggie', 'Hello.') }, 403);
  await no({ persona: 'mochi', text: 'Hello.', stamp: sign('reggie', 'Hello.') }, 403);
  await no({ persona: 'constructor', text: 'Hello.', stamp: 'x' }, 400);
  await no({ persona: 'reggie', text: 'Hello.', stamp: sign('reggie', 'Hello.') }, 403, 'https://elsewhere.example');
  assert.strictEqual(calls.length, n, 'nothing refused may reach the voice service');
  const d = deps(); let last;
  for (let i = 0; i < 26; i++) last = await handler(ev({ persona: 'mochi', text: 'No.', stamp: sign('mochi', 'No.'), vid: 'v' }), null, d);
  assert.strictEqual(last.statusCode, 429); assert(JSON.parse(last.body).limit);
  const bad = await handler(ev({ persona: 'mochi', text: 'No.', stamp: sign('mochi', 'No.') }), null, { store: store(), fetch: async () => ({ ok: false, status: 401 }) });
  assert.strictEqual(bad.statusCode, 502);
  assert.strictEqual(_internals.forVoice('Hi! Dr. Oroszi is **here**.'), 'Hi! Dr. Or-zee is here.');
  // Ted: his Azure robot voice, and no stand-in if Azure says no
  const az = []; const azOk = async (text, voice) => { az.push([text, voice]); return Buffer.from('ted'); };
  const tedAsk = { persona: 'ted', text: 'Pull up a chair.', stamp: sign('ted', 'Pull up a chair.') };
  const t1 = await handler(ev(tedAsk), null, { ...deps(), azureSpeak: azOk, azureEnv: async () => ({}) });
  assert.strictEqual(t1.statusCode, 200); assert.strictEqual(az[0][1], 'en-US-ChristopherMultilingualNeural');
  const before = calls.length;
  const t2 = await handler(ev(tedAsk), null, { ...deps(), azureSpeak: async () => { throw new Error('azure_401'); }, azureEnv: async () => ({}) });
  assert.strictEqual(t2.statusCode, 502); assert.strictEqual(calls.length, before, 'no stand-in voice for Ted');
  // Elle: fixed lines only, her Azure voice, made once, and the same words as the page
  const kept = new Map(); const clips = { get: async (k) => kept.get(k) || null, set: async (k, v) => { kept.set(k, new Uint8Array(v).buffer); } };
  const elle = (id) => handler({ httpMethod: 'GET', headers: {}, queryStringParameters: { elle: id } }, null, { clips, azureSpeak: azOk, azureEnv: async () => ({}) });
  az.length = 0; assert.strictEqual((await elle('hello')).headers['Content-Type'], 'audio/mpeg'); assert.strictEqual((await elle('hello')).statusCode, 200);
  assert.strictEqual(az.length, 1, 'made once, then kept'); assert.strictEqual(az[0][1], 'en-US-LunaNeural');
  assert.strictEqual((await elle('constructor')).statusCode, 404);
  const page = require('fs').readFileSync(require('path').join(__dirname, '..', 'etl-robot-store.html'), 'utf8');
  const shown = new Function('return ' + /const ELLE_SAYS = (\{.*?\n\});/s.exec(page)[1])();
  assert.deepStrictEqual(shown, require('../netlify/functions/_elle-lines.js'), 'what Elle says is what is shown');
  // the dogs and the food: fixed lines only, each dog's own voice, made once, the same words as the page, and nobody is asked to buy
  const dish = (dog, food) => handler({ httpMethod: 'GET', headers: {}, queryStringParameters: { dog, food } }, null, { clips, fetch: fetchOk });
  calls.length = 0; assert.strictEqual((await dish('mochi', 'pizza')).statusCode, 200); await dish('mochi', 'pizza');
  assert.strictEqual(calls.length, 1, 'made once, then kept'); assert(calls[0][0].endsWith('/' + _internals.VOICES.mochi)); assert.strictEqual(calls[0][1].text, 'Pizza. Excellent.');
  assert.strictEqual((await dish('mochi', 'constructor')).statusCode, 404); assert.strictEqual((await dish('constructor', 'pizza')).statusCode, 404);
  const foods = new Function('return ' + /const DOG_FOOD = (\{.*?\n\});/s.exec(page)[1])();
  assert.deepStrictEqual(foods, require('../netlify/functions/_dog-food-lines.js'), 'what the dogs say is what is shown');
  Object.values(foods).forEach((f) => { assert.deepStrictEqual(Object.keys(f).sort(), ['biscuit', 'mochi', 'reggie']); Object.values(f).forEach((x) => { assert(!/\b(buy|order|purchase|price|store)\b/i.test(x), x); assert(!/[\u2013\u2014]/.test(x), x); }); });
  // the princesses: one recording each, never the live voice service, and a line that says a computer made her voice
  const fs = require('fs'), path = require('path'), ladies = Object.keys(new Function('return ' + /const EVERLY = (\{.*?\n\});/s.exec(page)[1])()), take = /const EVERLY_TAKE = (\d+)/.exec(page)[1];
  assert.strictEqual(ladies.length, 10); const meet = /\nfunction meetLady\(i\)\{.*?\n\}/s.exec(page)[0]; assert(meet.includes("audio:'/audio/princesses/'") && !meet.includes('store-voice') && !/stamp|line:/.test(meet));
  for (const w of ladies) { assert.strictEqual(_internals.VOICES[w], undefined); assert.strictEqual((await dish(w, 'pizza')).statusCode, 404); }
  assert(/id="ladyNote".*This voice was made by a computer.*ages 13 and up/.test(page) && /lists:.*?The voice that plays from the base is made by a computer/s.test(page), 'visitors are told that a computer made the voice, in the corner and on the Buy page');
  const dir = path.join(__dirname, '..', 'audio', 'princesses'); if (fs.existsSync(dir)) ladies.forEach((w) => assert(fs.statSync(path.join(dir, w + '-store_v' + take + '.mp3')).size > 10000, w));
  delete process.env.ELEVENLABS_API_KEY; assert.strictEqual(sign('reggie', 'x'), ''); assert.strictEqual(check('reggie', 'x', 'a'.repeat(64)), false);
  console.log('store voice: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
