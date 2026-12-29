/* _robot-units: every robot that is sold has its own ID and its own key, 2026-12-29. Dr. O: "So every robot should have its own ID, yes."

   WHY. Until now every board sent the same home access code, and the website knew a robot only by its character ("reggie"). Two people's Reggies would have shared one
   conversation and one day's limit, and a board in a buyer's house would have carried the code that opens Dr. O's own settings.

   HOW. A sold board sends two headers, x-robot-id (reggie-7k2m9q4x) and x-robot-key, and never the home access code. The record kept here says which character that ID is, so a
   board cannot ask to be another one. Only a fingerprint of the key is kept, never the key. Dr. O makes, lists and switches off robots with robot-units.js.
   Dr. O's own robots send the home access code as before, and nothing about them changes.

   WHAT A SOLD ROBOT KEEPS is filed under its own home (scoped, below): its conversation, its last words, its settings and its count for the day.
   A home is one robot, or robots sold to live together (the twins, the three dogs). Each still has its own ID and key, and they know each other the way Dr. O's do.
   Dr. O's private family notes are never given to a sold robot. */
const crypto = require('crypto');

const PREFIX = 'unit/';
const LETTERS = '23456789abcdefghjkmnpqrstuvwxyz';      // no 0, 1, i, l or o, because an ID is read off a card
const SERIAL = 8;
const ID = /^([a-z0-9]+(?:-[a-z0-9]+)*)-([2-9a-hjkmnp-z]{8})$/;
const KEY = /^rk_[a-f0-9]{48}$/;

const fingerprint = (key) => crypto.createHash('sha256').update(String(key)).digest('hex');
const newKey = () => 'rk_' + crypto.randomBytes(24).toString('hex');
function newId(robot) {
  let s = '';
  for (let i = 0; i < SERIAL; i++) s += LETTERS[crypto.randomInt(LETTERS.length)];
  return robot + '-' + s;
}
function same(a, b) {
  const x = Buffer.from(String(a)), y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

async function openStore(event) {
  const { getStore, connectLambda } = require('@netlify/blobs');
  try { if (event) connectLambda(event); } catch (_) {}
  return getStore('robot_units');
}

/* Who is calling. null: no robot ID was sent, so this is one of Dr. O's own robots and the home access code decides, as before.
   Otherwise { ok: true, id, home, robot, mates }, or { ok: false, code, error }. A record that cannot be read is a refusal, never a pass. */
async function fromRequest(event, deps = {}) {
  const h = (event && event.headers) || {};
  const id = String(h['x-robot-id'] || h['X-Robot-Id'] || '').trim().toLowerCase();
  const key = String(h['x-robot-key'] || h['X-Robot-Key'] || '').trim();
  if (!id && !key) return null;
  const no = { ok: false, code: 401, error: 'wrong_robot_key' };
  const m = ID.exec(id);
  if (!m || !KEY.test(key)) return no;
  let rec;
  try { rec = await (deps.unitStore || await openStore(event)).get(PREFIX + id, { type: 'json' }); } catch (_) { return { ok: false, code: 503, error: 'store_unavailable' }; }
  if (!rec || !rec.key_hash || !same(rec.key_hash, fingerprint(key))) return no;
  if (rec.off) return { ok: false, code: 403, error: 'robot_switched_off' };
  return { ok: true, id, home: rec.home || id, robot: rec.robot, mates: rec.mates || [] };
}

/* Everything a sold robot keeps goes under its home, and every name in there begins with the character, so robots who live together never mix. The one exception is a fixed line made once in a character's voice (a game line, a hum): it holds nothing about
   anybody, so all the robots of that character share it and it is paid for once. */
const SHARED = /^(?:line|radio)-[a-f0-9]{24,40}$/;
function scopedBlobs(store, unit) {
  const k = (key) => (SHARED.test(key) ? key : 'home/' + unit.home + '/' + key);
  return { get: (key, o) => store.get(k(key), o), set: (key, v, o) => store.set(k(key), v, o), setJSON: (key, v) => store.setJSON(k(key), v) };
}
/* The quick place (the database) files a row under a short name, and cuts it at 64 letters, so only the last eight letters of the home's ID go in front. */
function scopedQuick(db, unit) {
  const k = (key) => 'u' + unit.home.slice(-SERIAL) + '-' + key;
  return { get: (key) => db.get(k(key)), set: (key, v) => db.set(k(key), v) };
}
/* The last thing said by each robot in this home, so one can tell its own voice coming back, or a mate's. It never sees, or fills up, the list Dr. O's own robots share. */
function scopedSaid(quick, unit) {
  return {
    all: async () => {
      const out = {};
      await Promise.all([unit.robot].concat(unit.mates).map(async (r) => { const v = await quick.get(r + '-said'); if (v) out[r] = v; }));
      return out;
    },
    set: (robot, v) => quick.set(robot + '-said', v),
  };
}

module.exports = { PREFIX, ID, fingerprint, newKey, newId, openStore, fromRequest, scopedBlobs, scopedQuick, scopedSaid };
