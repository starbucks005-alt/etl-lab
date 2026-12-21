// Ted's spoken bio (netlify/functions/ted-bio-voice.js): his Azure robot voice, the same words the store shows, made once and kept.
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const fn = require('../netlify/functions/ted-bio-voice.js');
const { BIO, VOICE } = fn._internals;

(async () => {
  assert.strictEqual(VOICE, 'en-US-ChristopherMultilingualNeural');
  const page = fs.readFileSync(path.join(__dirname, '..', 'etl-robot-store.html'), 'utf8');
  const m = /<details id="tedBioWords"[^>]*><summary>[^<]*<\/summary>(.*?)<\/details>/.exec(page);
  assert.ok(m, 'bio words on the page');
  const shown = [...m[1].matchAll(/<p>(.*?)<\/p>/g)].map((x) => x[1].replace(/&amp;/g, '&'));
  assert.deepStrictEqual(shown, BIO, 'what is spoken is what is shown');
  assert.ok(!/\u2014/.test(BIO.join(' ')), 'no long dashes');

  const kept = new Map(); let spoken = 0;
  const store = { get: async (k) => kept.get(k) || null, set: async (k, v) => { kept.set(k, v); } };
  const deps = { store, azureEnv: async () => ({}), azureSpeak: async (text, voice) => { spoken++; assert.strictEqual(voice, VOICE); assert.ok(text.startsWith("Hey, I'm Ted.")); return Buffer.from('mp3'); } };
  const r1 = await fn.handler({ httpMethod: 'GET' }, {}, deps);
  assert.strictEqual(r1.statusCode, 200); assert.strictEqual(r1.headers['Content-Type'], 'audio/mpeg'); assert.ok(r1.isBase64Encoded);
  const r2 = await fn.handler({ httpMethod: 'GET' }, {}, { ...deps, store: { get: async (k) => { const v = kept.get(k); return v && new Uint8Array(v).buffer; }, set: async () => {} } });
  assert.strictEqual(r2.statusCode, 200); assert.strictEqual(spoken, 1, 'made once, then kept');

  const r3 = await fn.handler({ httpMethod: 'GET' }, {}, { store: { get: async () => null, set: async () => {} }, azureEnv: async () => ({}), azureSpeak: async () => { throw new Error('no_azure_key'); } });
  assert.strictEqual(r3.statusCode, 503, 'no stand-in voice');
  assert.strictEqual((await fn.handler({ httpMethod: 'POST' }, {}, deps)).statusCode, 405);
  console.log('ted-bio-voice: ok');
})().catch((e) => { console.error(e); process.exit(1); });
