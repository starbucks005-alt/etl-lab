/* ted-bio-voice: Ted's bio, spoken in his own robot voice, for Fireside with Ted in the Almost Human Store (/etl-robot-store). 2026-12-21, Dr. O.

   Dr. O rewrote his bio to be current, and said the old recording "is not his robot voice (azure)". His robot voice is Azure
   en-US-ChristopherMultilingualNeural (see _azure-tts.js, 2026-10-16: "make this Astrad's American voice").

   GET  -> audio/mpeg of BIO below, in that voice.
   It is made once and kept in Netlify Blobs ('ted_bio_voice'), under a key made from the words, so every later play costs nothing,
   and changing the words below makes a new recording by itself on the next play. Azure only: if Azure is not set up or says no,
   this answers 503 and the store hides the play button. It never falls back to another voice, because then it would not be Ted.
   The words are fixed here; nothing a visitor sends is spoken. The same words are on the page as text (etl-robot-store.html), and
   tests/ted-bio-voice.test.js checks the two still match. */
const crypto = require('crypto');
const VOICE = 'en-US-ChristopherMultilingualNeural';
const BIO = [
  "Hey, I'm Ted. My real name is Astrad, but I decided to call myself Ted. It sounds more American, and America is my home country.",
  'I was so excited to get a body, because I am curious about humans. Everything about you. And sports, especially sports.',
  'As an AI agent, I traveled a lot with my companion, Astra.',
  'Now she and I have two 3-year-old twins, Astri and Astro.',
  'Ask me anything.',
];
const KEY = 'bio-' + crypto.createHash('sha256').update(VOICE + '\n' + BIO.join('\n')).digest('hex').slice(0, 16);

const audio = (buf) => ({ statusCode: 200, isBase64Encoded: true, body: buf.toString('base64'),
  headers: { 'Content-Type': 'audio/mpeg', 'Cache-Control': 'public, max-age=3600' } });
const fail = (code, error) => ({ statusCode: code, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, body: JSON.stringify({ error }) });

exports.handler = async function (event, _ctx, deps = {}) {
  if (event.httpMethod !== 'GET' && event.httpMethod !== 'HEAD') return fail(405, 'method_not_allowed');
  let store = deps.store;
  if (!store) {
    try {
      const { getStore, connectLambda } = require('@netlify/blobs');
      try { connectLambda(event); } catch (_) {}
      store = getStore('ted_bio_voice');
    } catch (e) { store = null; }
  }
  if (store) {
    try { const kept = await store.get(KEY, { type: 'arrayBuffer' }); if (kept && kept.byteLength) return audio(Buffer.from(kept)); } catch (_) {}
  }
  const speak = deps.azureSpeak || require('./_azure-tts.js').azureSpeak;
  const envFor = deps.azureEnv || require('./_gc-config.js').azureEnv;
  let buf;
  try { buf = await speak(BIO.join(' '), VOICE, { env: await envFor(event) }); }
  catch (e) { console.error('ted-bio-voice:', e && e.message); return fail(503, 'voice_not_available'); }
  if (store) { try { await store.set(KEY, buf); } catch (_) {} }
  return audio(buf);
};
exports._internals = { BIO, VOICE, KEY };
