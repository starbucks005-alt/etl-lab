/* store-voice: Biscuit, Reggie, Mochi and Ted say their live answers out loud in the 3D store, and Elle says her lines (Dr. O, 2026-12-25).

   POST { persona, text, stamp, vid }  ->  { audio } (base64 mp3)  or  { error, limit? }

   GET ?dog=NAME&food=FOOD  ->  mp3 of what that dog says about that food (_dog-food-lines.js), made once and kept.
   GET ?elle=LINE  ->  mp3 of one of Elle's fixed lines (_elle-lines.js), made once and kept, so later plays cost nothing.

   The voices are Dr. O's own picks, the ones in the agent directory. The dogs are ElevenLabs. Ted and Elle are Azure, and if Azure
   says no they stay silent: another voice would not be them. Only words that store-chat.js stamped are spoken.
   The words are always on the screen as well, so when this fails the chat carries on in silence.
   Cost control: same site only, a daily limit per visitor, per network address and in total. No text is stored. */
const { getStore, connectLambda } = require('@netlify/blobs');
const { check } = require('./_store-voice-sign.js');

const VOICES = { reggie: 'uq0HIbNZKn11Hs5ifEdd', biscuit: 'MgqVq3OCTPeVHCEDr4HU', mochi: 'I8ERYU9lOxALy2vtIvHd' };
const AZURE = { ted: 'en-US-ChristopherMultilingualNeural', elle: 'en-US-LunaNeural' };
const ELLE = require('./_elle-lines.js');
const DOG_FOOD = require('./_dog-food-lines.js');
const crypto = require('crypto');
const MODEL = 'eleven_turbo_v2_5';
const MAX_CHARS = 1300;
const LIMIT_VISITOR = 25;
const LIMIT_ADDRESS = 50;
const LIMIT_TOTAL = 200;
const ALLOWED_HOSTS = new Set(['emerging-tech-lab.com', 'www.emerging-tech-lab.com']);

const json = (statusCode, body) => ({ statusCode, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, body: JSON.stringify(body) });
function hostOf(v) { try { return new URL(v).hostname.toLowerCase(); } catch (e) { return ''; } }
async function bump(store, key, limit) {
  let n = 0;
  try { const v = await store.get(key, { type: 'json' }); if (v && typeof v.n === 'number') n = v.n; } catch (e) {}
  if (n >= limit) return false;
  try { await store.setJSON(key, { n: n + 1 }); } catch (e) {}
  return true;
}
/* What the voice gets: no stars or hash marks, and the two names it says wrong, spelled the way gc-voice.js does. */
function forVoice(text) {
  return text.replace(/[*_#`]/g, '').replace(/\bOroszi\b/gi, 'Or-zee').replace(/\bMillan\b/g, 'Mah-lawn').replace(/\s+/g, ' ').trim();
}

async function azure(event, deps, who, text) {
  const speak = (deps && deps.azureSpeak) || require('./_azure-tts.js').azureSpeak;
  const envFor = (deps && deps.azureEnv) || require('./_gc-config.js').azureEnv;
  return speak(text, AZURE[who], { env: await envFor(event) });
}
async function eleven(deps, who, text) {
  const r = await ((deps && deps.fetch) || fetch)('https://api.elevenlabs.io/v1/text-to-speech/' + VOICES[who], {
    method: 'POST', headers: { 'xi-api-key': process.env.ELEVENLABS_API_KEY, 'Content-Type': 'application/json', Accept: 'audio/mpeg' },
    body: JSON.stringify({ text, model_id: MODEL, voice_settings: { stability: 0.45, similarity_boost: 0.8, style: 0.15, use_speaker_boost: true } })
  });
  if (!r.ok) throw new Error('voice_' + r.status);
  return Buffer.from(await r.arrayBuffer());
}
const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
/* A fixed line: Elle at the desk, or a dog and a food. Made the first time somebody plays it, then kept, so it is paid for once. */
async function fixedLine(event, deps) {
  const q = event.queryStringParameters || {};
  const who = q.elle ? 'elle' : String(q.dog || ''), food = String(q.food || '');
  const words = who === 'elle' ? (own(ELLE, q.elle) && ELLE[q.elle]) : (own(DOG_FOOD, food) && own(DOG_FOOD[food], who) && DOG_FOOD[food][who]);
  if (!words) return json(404, { error: 'no such line' });
  const text = forVoice(words);
  const key = who + '-' + crypto.createHash('sha256').update((AZURE[who] || VOICES[who]) + '\n' + text).digest('hex').slice(0, 16);
  const mp3 = (buf) => ({ statusCode: 200, isBase64Encoded: true, body: buf.toString('base64'), headers: { 'Content-Type': 'audio/mpeg', 'Cache-Control': 'public, max-age=3600' } });
  let store = deps && deps.clips;
  if (!store) { try { try { connectLambda(event); } catch (_) {} store = getStore('store_voice_clips'); } catch (e) { store = null; } }
  if (store) { try { const kept = await store.get(key, { type: 'arrayBuffer' }); if (kept && kept.byteLength) return mp3(Buffer.from(kept)); } catch (_) {} }
  let buf;
  try { buf = await (AZURE[who] ? azure(event, deps, who, text) : eleven(deps, who, text)); } catch (e) { console.error('store-voice ' + who + ':', e && e.message); return json(503, { error: 'voice not available' }); }
  if (store) { try { await store.set(key, buf); } catch (_) {} }
  return mp3(buf);
}

exports.handler = async (event, context, deps) => {
  if (event.httpMethod === 'GET') return fixedLine(event, deps);
  if (event.httpMethod !== 'POST') return json(405, { error: 'method not allowed' });
  const h = event.headers || {};
  if (![h.origin || h.Origin, h.referer || h.Referer].some((v) => ALLOWED_HOSTS.has(hostOf(v || '')))) return json(403, { error: 'same site only' });
  let body;
  try { body = JSON.parse(event.body || '{}') || {}; } catch (e) { return json(400, { error: 'invalid json' }); }
  const persona = String(body.persona || ''), text = String(body.text || '');
  if (persona !== 'ted' && !Object.prototype.hasOwnProperty.call(VOICES, persona)) return json(400, { error: 'no such voice' });
  if (!text || text.length > MAX_CHARS) return json(400, { error: 'nothing to say' });
  if (!process.env.ELEVENLABS_API_KEY) { console.error('store-voice: no ELEVENLABS_API_KEY'); return json(500, { error: 'voice is not set up (key)' }); }
  if (!check(persona, text, body.stamp)) return json(403, { error: 'not something that was said in the store' });
  const say = forVoice(text);
  if (!say) return json(400, { error: 'nothing to say' });

  let store = deps && deps.store;
  if (!store) {
    try { connectLambda(event); } catch (e) { console.error('store-voice: connectLambda failed:', e && e.message); }
    try { store = getStore('store_chat_caps'); } catch (e) { console.error('store-voice: getStore failed:', e && e.message); return json(500, { error: 'voice is not set up (limits)' }); }
  }
  const vid = String(body.vid || '').replace(/[^a-zA-Z0-9_-]/g, '').slice(0, 40) || 'anon';
  const ip = String(h['x-nf-client-connection-ip'] || h['x-forwarded-for'] || 'noip').split(',')[0].trim().replace(/[^0-9a-fA-F:.]/g, '').slice(0, 45) || 'noip';
  const day = new Date().toISOString().slice(0, 10) + ':voice';
  const ok = await bump(store, day + ':v:' + vid, LIMIT_VISITOR) && await bump(store, day + ':ip:' + ip, LIMIT_ADDRESS) && await bump(store, day + ':all', LIMIT_TOTAL);
  if (!ok) return json(429, { error: 'daily limit', limit: true });

  try {
    if (persona === 'ted') return json(200, { audio: (await azure(event, deps, 'ted', say)).toString('base64') });
    return json(200, { audio: (await eleven(deps, persona, say)).toString('base64') });
  } catch (e) { console.error('store-voice:', e && e.message); return json(502, { error: 'voice unreachable' }); }
};
exports._internals = { forVoice, VOICES, AZURE };
