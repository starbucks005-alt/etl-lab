/* story-box: the story library for a companion box, 2026-12-29. Dr. O: buyers pick recorded stories, the box downloads them overnight, and they play with no Wi-Fi. "new stories weekly".

   ANYONE
     GET ?catalog=1                 -> {series:[{id, title, companion, blurb, episodes:[{id, n, title, seconds, bytes, v}]}], more}     only stories that are recorded in full
     GET ?sample=series/episode     -> the first half minute, as an mp3
     GET ?play=series/episode       -> the whole story, only for the ones named in stories.json "store_full" (the 3D store's try-it page, story-corner.html); a million bytes at a time, as a browser asks
   A BUYER, with the box code from the card in the box (7k2m9q4x-h4t9wp: the end of the box's ID, then six secret letters)
     POST {action:'open', code}                                     -> what is picked, what is on the box, when the box last checked in
     POST {action:'save', code, picks:[ids], follow:[series], zone, now:true|false}     now: do not wait for tonight
   A BOX, headers x-robot-id and x-robot-key (_robot-units.js)
     GET ?list=1                    -> plain text, what should be on the card (see listText)
     GET ?get=series/episode&v=1&from=0   -> up to a million bytes of it. Only a story that was picked.
     POST {action:'report', have:['series/episode:1'], free_mb, trouble}
   DR. O, header x-sun-key (the owner's code only)
     GET ?check=1                   -> every episode: recorded or not, its real length, whether every byte of it is sound, and the parts left out
     POST {action:'make_code', id}  -> {code}   shown this once; a new one replaces the old

   A story is offered when it is recorded, no part of it was left out, and good-company/stories.json does not hold it back ("hold": true, or "from": "2027-01-08" for one that comes out that day).
   The store can be up to a minute behind what was just saved. So the buyer's choices (box/ID) and the box's own reports (seen/ID) are kept apart: neither can write over the other.
   The recordings themselves (store box_stories) are only ever read. Clean copies, picks and codes are kept in a store of their own (box_library).
   On the live site since 2026-12-29. NOT TRIED with a real box. tests/story-box.test.js runs it with stand-ins. */
const crypto = require('crypto');
const sun = require('./_sun.js');
const units = require('./_robot-units.js');
const { clean } = require('./_mp3-clean.js');

let LIBRARY = { series: [] };
try { LIBRARY = require('../../good-company/stories.json'); } catch (_) {}

const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type, x-sun-key, x-robot-id, x-robot-key', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS' };
const json = (statusCode, o) => ({ statusCode, headers: Object.assign({ 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, CORS), body: JSON.stringify(o) });
const text = (s) => ({ statusCode: 200, headers: Object.assign({ 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }, CORS), body: s });
const sound = (buf, extra) => ({ statusCode: 200, headers: Object.assign({ 'Content-Type': 'audio/mpeg' }, CORS, extra), body: buf.toString('base64'), isBase64Encoded: true });

const EP = /^[a-z0-9-]{1,60}\/[a-z0-9-]{1,60}$/;
const CODE = /^([2-9a-hjkmnp-z]{8})-?([2-9a-hjkmnp-z]{6})$/;
const LETTERS = '23456789abcdefghjkmnpqrstuvwxyz';
const CHUNK = 1000000, SAMPLE_SECONDS = 30, PREPARE_AT_ONCE = 4;
const TRIES = 10, TRIES_MS = 3600000;
const NIGHT_FROM = 1, NIGHT_TO = 5;                      // one to five in the morning, where the box lives
const WAIT_DAY = 1800, WAIT_SOON = 600;                  // how long a box waits before it asks again, in seconds

const blob = (id) => id.replace('/', '-');
const hash = (s) => crypto.createHash('sha256').update(String(s)).digest('hex');

async function openStores(event) {
  const { getStore, connectLambda } = require('@netlify/blobs');
  try { if (event) connectLambda(event); } catch (_) {}
  return { recordings: getStore('box_stories'), mine: getStore('box_library'), live: true };
}
const readJson = async (store, key, or) => { const v = await store.get(key, { type: 'json' }); return v === null || v === undefined ? or : v; };

/* What is known of one recorded version. A version never changes, so once known it is remembered here too, for the minute in which the store may not show it yet. */
const KNOWN = new Map();
async function metaOf(st, id, v) {
  const k = id + '_v' + v;
  if (st.live && KNOWN.has(k)) return KNOWN.get(k);
  const m = await readJson(st.mine, 'meta/' + id, null);
  if (!m || m.v !== v) return null;
  if (st.live) KNOWN.set(k, m);
  return m;
}
/* The clean copy of one recorded version, made the first time it is wanted. */
async function prepare(st, id, v) {
  const mk = 'meta/' + id;
  const m = await metaOf(st, id, v);
  if (m) return m;
  const raw = await st.recordings.get('ep-' + blob(id) + '_v' + v, { type: 'arrayBuffer' });
  if (!raw || !raw.byteLength) return { v, missing: true };
  const c = clean(raw);
  const meta = { v, bytes: c.audio.length, seconds: c.seconds, junk: c.junk, rates: c.rates, sha: hash256(c.audio) };
  await st.mine.set('clean/' + id + '_v' + v, c.audio);
  await st.mine.setJSON(mk, meta);
  if (st.live) KNOWN.set(id + '_v' + v, meta);
  return meta;
}
const hash256 = (buf) => crypto.createHash('sha256').update(buf).digest('hex');
/* Whole: it is all sound, at one speed. A few stray bytes where two pieces meet are cut out and do no harm; more than one in two hundred means something is wrong with it. */
const sounds = (m) => !!(m && !m.missing && m.bytes > 1000 && m.junk * 200 <= m.bytes && m.rates.length === 1);

const today = (now) => new Date(now).toISOString().slice(0, 10);
const offered = (e, id, idx, now) => !!idx.ids[id] && !(idx.skipped || {})[id] && !e.hold && !(e.from && e.from > today(now));

/* Every story a buyer may have. A recording not looked at yet is prepared here, a few at a time; more: true means ask again for the rest. */
async function catalog(st, lib, now) {
  const idx = Object.assign({ ids: {} }, await readJson(st.recordings, 'index', {}));
  let left = PREPARE_AT_ONCE, more = false;
  const series = [], byId = {};
  for (const s of lib.series || []) {
    const eps = [];
    for (const e of s.episodes || []) {
      const id = s.id + '/' + e.id;
      if (!offered(e, id, idx, now)) continue;
      const v = idx.ids[id];
      let m = await metaOf(st, id, v);
      if (!m) { if (left <= 0) { more = true; continue; } left--; m = await prepare(st, id, v); }
      if (!sounds(m)) continue;
      const row = { id, n: e.n, title: e.title, seconds: m.seconds, bytes: m.bytes, v };
      if ((lib.store_full || []).indexOf(id) >= 0) row.full = true;
      eps.push(row); byId[id] = Object.assign({ sha: m.sha, series: s.title }, row);
    }
    if (eps.length) series.push(Object.assign({ id: s.id, title: s.title, companion: s.companion || '', blurb: s.blurb || '', episodes: eps }, s.room ? { room: s.room } : {}));      // room: the storyteller can stand in the visitor's room (story-room.js)
  }
  return { series, byId, more };
}

/* Everything about one box: what the buyer chose, and what the box last said. Send now lasts until all of it has arrived, a day at most. */
const NOW_LASTS = 86400000;
async function boxRecord(st, id, cat, now) {
  const [rec, said] = await Promise.all([readJson(st.mine, 'box/' + id, {}), readJson(st.mine, 'seen/' + id, {})]);
  Object.assign(rec, { have: said.have || {}, seen: said.seen || 0, trouble: said.trouble || '' });
  rec.now = hurry(rec, cat, now);
  return rec;
}
const hurry = (rec, cat, now) => !!rec.now_at && now - rec.now_at < NOW_LASTS && wanted(rec, cat).some((x) => rec.have[x] !== cat.byId[x].v);

/* What should be on the box now: the picks, and anything new in a series the buyer follows. A story that has gone from the library is let go. */
function wanted(rec, cat) {
  const out = (rec.picks || []).filter((id) => cat.byId[id]);
  for (const s of cat.series) {
    const known = (rec.follow || {})[s.id];
    if (known) for (const e of s.episodes) if (known.indexOf(e.id) < 0 && out.indexOf(e.id) < 0) out.push(e.id);
  }
  return out;
}

function hourIn(zone, now) {
  try { return Number(new Intl.DateTimeFormat('en-US', { timeZone: zone, hour: 'numeric', hourCycle: 'h23' }).format(new Date(now))); } catch (_) { return null; }
}
const goodZone = (z) => typeof z === 'string' && z.length < 60 && hourIn(z, 0) !== null;
const plain = (s) => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2018\u2019]/g, "'").replace(/[^ -~]/g, ' ').replace(/\|/g, ' ').trim().slice(0, 80);

/* For the box, one line each:  go=1 (download now) or 0, wait=seconds until it should ask again, then
   s|series/episode|version|bytes|sha256|seconds|episode number|series title|title        and end= with how many, so a list cut short on the way is never obeyed.
   keep=1 means the library is still getting ready and the list may be short: the box takes nothing off its card this time. */
function listText(rec, cat, now) {
  const ids = wanted(rec, cat);
  const h = hourIn(rec.zone || 'America/New_York', now);
  const go = !!rec.now || (h >= NIGHT_FROM && h < NIGHT_TO);
  const rows = ids.map((id) => { const e = cat.byId[id]; return ['s', id, e.v, e.bytes, e.sha, Math.round(e.seconds), e.n, plain(e.series), plain(e.title)].join('|'); });
  return ['go=' + (go ? 1 : 0), 'wait=' + (cat.more || rec.now ? WAIT_SOON : WAIT_DAY)].concat(cat.more ? ['keep=1'] : [], rows, 'end=' + rows.length).join('\n') + '\n';
}

function view(rec, cat, unit, now) {
  const ids = wanted(rec, cat), have = rec.have || {};
  return {
    box: unit.id.slice(-8), picks: ids, follow: Object.keys(rec.follow || {}),
    on_box: Object.keys(have).filter((id) => cat.byId[id] && have[id] === cat.byId[id].v),
    now: !!rec.now, seen_minutes: rec.seen ? Math.max(0, Math.round((now - rec.seen) / 60000)) : null, trouble: rec.trouble || '',
  };
}

/* The code on the card. Ten wrong tries lock that box's code for the rest of the hour. */
async function buyer(st, unitStore, raw, now) {
  const m = CODE.exec(String(raw || '').trim().toLowerCase().replace(/\s+/g, ''));
  if (!m) return { code: 401, error: 'wrong_code' };
  const tk = 'tries/' + m[1];
  const t = await readJson(st.mine, tk, { n: 0, at: 0 });
  const fresh = now - t.at < TRIES_MS;
  if (fresh && t.n >= TRIES) return { code: 429, error: 'too_many_tries' };
  const c = await readJson(st.mine, 'code/' + m[1], null);
  const good = c && crypto.timingSafeEqual(Buffer.from(c.code_hash), Buffer.from(hash(m[1] + '-' + m[2])));
  if (!good) { await st.mine.setJSON(tk, { n: fresh ? t.n + 1 : 1, at: fresh ? t.at : now }); return { code: 401, error: 'wrong_code' }; }
  const u = await readJson(unitStore, units.PREFIX + c.id, null);
  if (!u || u.off) return { code: 403, error: 'box_switched_off' };
  return { unit: u };
}

async function owner(event, deps) {
  const a = await sun.authorized(event, deps.env, deps.loadCfg);
  return a.ok ? (a.who === 'owner' ? null : { code: 403, error: 'owner_only' }) : a;
}

exports.handler = async (event, deps = {}) => {
  if (event.httpMethod === 'OPTIONS') return { statusCode: 204, headers: CORS, body: '' };
  if (event.httpMethod !== 'GET' && event.httpMethod !== 'POST') return json(405, { error: 'method_not_allowed' });
  const now = deps.now ? deps.now() : Date.now(), lib = deps.library || LIBRARY;
  const q = event.queryStringParameters || {};
  try {
    const st = deps.stores || await openStores(event);
    const unitStore = deps.unitStore || await units.openStore(event);

    if (event.httpMethod === 'GET') {
      if (q.catalog) { const c = await catalog(st, lib, now); return json(200, { series: c.series, more: c.more }); }

      if (q.sample) {
        const id = String(q.sample), c = EP.test(id) ? await catalog(st, lib, now) : { byId: {} };
        const e = c.byId[id]; if (!e) return json(404, { error: 'no_such_story' });
        const buf = await st.mine.get('clean/' + id + '_v' + e.v, { type: 'arrayBuffer' });
        return sound(clean(buf, SAMPLE_SECONDS).audio, { 'Cache-Control': 'public, max-age=86400' });
      }

      if (q.play) {
        const id = String(q.play), c = EP.test(id) ? await catalog(st, lib, now) : { byId: {} };
        const e = c.byId[id]; if (!e || !e.full) return json(404, { error: 'no_such_story' });
        const buf = Buffer.from(await st.mine.get('clean/' + id + '_v' + e.v, { type: 'arrayBuffer' }));
        const h = event.headers || {}, m = /^bytes=(\d*)-(\d*)$/.exec(String(h.range || h.Range || 'bytes=0-').trim());
        let from = m && m[1] !== '' ? Number(m[1]) : null, to = m && m[2] !== '' ? Number(m[2]) : null;
        if (from === null && to !== null) { from = buf.length - to; to = null; }                       // bytes=-500 is the last 500
        from = Math.max(0, from || 0); to = Math.min(to === null ? buf.length - 1 : to, from + CHUNK - 1, buf.length - 1);
        if (from >= buf.length || from > to) return { statusCode: 416, headers: Object.assign({ 'Content-Range': 'bytes */' + buf.length }, CORS), body: '' };
        return Object.assign(sound(buf.subarray(from, to + 1), { 'Cache-Control': 'private, no-store', 'Accept-Ranges': 'bytes', 'Content-Range': 'bytes ' + from + '-' + to + '/' + buf.length }), { statusCode: 206 });
      }

      if (q.check) {
        const no = await owner(event, deps); if (no) return json(no.code, { error: no.error });
        const idx = Object.assign({ ids: {} }, await readJson(st.recordings, 'index', {}));
        const rows = []; let left = PREPARE_AT_ONCE, more = false;
        for (const s of lib.series || []) for (const e of s.episodes || []) {
          const id = s.id + '/' + e.id, v = idx.ids[id], out = (idx.skipped || {})[id];
          const row = { id, series: s.title, n: e.n, title: e.title, recorded: !!v, held: !!e.hold || !!(e.from && e.from > today(now)), left_out: out ? out.n : 0, left_out_who: out ? out.who : [] };
          if (v) {
            let m = await metaOf(st, id, v);
            if (!m) { if (left > 0) { left--; m = await prepare(st, id, v); } else { more = true; m = null; } }
            if (m) Object.assign(row, { v, seconds: m.seconds, bytes: m.bytes, whole: sounds(m), junk: m.junk, rate: (m.rates || [])[0] || 0 });
          }
          row.offered = !!(row.whole && offered(e, id, idx, now));
          rows.push(row);
        }
        return json(200, { episodes: rows, more });
      }

      const u = await units.fromRequest(event, { unitStore });
      if (!u) return json(401, { error: 'wrong_robot_key' });
      if (!u.ok) return json(u.code, { error: u.error });
      const cat = await catalog(st, lib, now);
      const rec = await boxRecord(st, u.id, cat, now);
      if (q.list) return text(listText(rec, cat, now));
      if (q.get) {
        const id = String(q.get), e = cat.byId[id];
        if (!e || wanted(rec, cat).indexOf(id) < 0) return json(404, { error: 'not_picked' });
        if (Number(q.v) !== e.v) return json(409, { error: 'newer_version' });
        const buf = Buffer.from(await st.mine.get('clean/' + id + '_v' + e.v, { type: 'arrayBuffer' }));
        const from = Math.floor(Number(q.from) || 0);
        if (from < 0 || from >= buf.length) return json(416, { error: 'past_the_end' });
        return sound(buf.subarray(from, from + CHUNK), { 'Cache-Control': 'private, no-store', 'X-Total': String(buf.length) });
      }
      return json(400, { error: 'nothing_asked' });
    }

    let body;
    try { body = JSON.parse(event.body || '{}') || {}; } catch (_) { return json(400, { error: 'bad_json' }); }

    if (body.action === 'make_code') {
      const no = await owner(event, deps); if (no) return json(no.code, { error: no.error });
      const id = String(body.id || '').toLowerCase(), m = units.ID.exec(id);
      const u = m ? await readJson(unitStore, units.PREFIX + id, null) : null;
      if (!u) return json(404, { error: 'unknown_id' });
      let tail = ''; for (let i = 0; i < 6; i++) tail += LETTERS[crypto.randomInt(LETTERS.length)];
      const code = m[2] + '-' + tail;
      await st.mine.setJSON('code/' + m[2], { id, code_hash: hash(code), made_at: now });
      return json(200, { id, code });
    }

    if (body.action === 'report') {
      const u = await units.fromRequest(event, { unitStore });
      if (!u) return json(401, { error: 'wrong_robot_key' });
      if (!u.ok) return json(u.code, { error: u.error });
      const said = {}, have = {};
      (Array.isArray(body.have) ? body.have : []).slice(0, 500).forEach((x) => { const m = /^([a-z0-9-]{1,60}\/[a-z0-9-]{1,60}):(\d{1,4})$/.exec(String(x)); if (m) have[m[1]] = Number(m[2]); });
      said.have = have; said.seen = now;
      said.trouble = /^[a-z_]{1,30}$/.test(String(body.trouble || '')) ? String(body.trouble) : '';
      if (Number(body.free_mb) >= 0) said.free_mb = Math.round(Number(body.free_mb));
      await st.mine.setJSON('seen/' + u.id, said);
      return json(200, { ok: true });
    }

    if (body.action === 'open' || body.action === 'save') {
      const b = await buyer(st, unitStore, body.code, now);
      if (b.error) return json(b.code, { error: b.error });
      const cat = await catalog(st, lib, now);
      const rec = await boxRecord(st, b.unit.id, cat, now);
      if (body.action === 'save') {
        if (cat.more) return json(503, { error: 'library_getting_ready' });
        rec.picks = Array.from(new Set((Array.isArray(body.picks) ? body.picks : []).map(String))).filter((id) => cat.byId[id]);
        rec.follow = {};       // from here on, only what comes out later is added for them
        (Array.isArray(body.follow) ? body.follow : []).forEach((sid) => { const s = cat.series.find((x) => x.id === sid); if (s) rec.follow[sid] = s.episodes.map((e) => e.id); });
        if (goodZone(body.zone)) rec.zone = body.zone;
        rec.now_at = body.now ? now : 0;
        await st.mine.setJSON('box/' + b.unit.id, { picks: rec.picks, follow: rec.follow, zone: rec.zone, now_at: rec.now_at });
        rec.now = hurry(rec, cat, now);
      }
      return json(200, view(rec, cat, b.unit, now));
    }
    return json(400, { error: 'unknown_action' });
  } catch (e) {
    console.error('[story-box]', e && e.message);
    return json(503, { error: 'store_unavailable' });
  }
};
exports._test = { listText, wanted, catalog, prepare, CHUNK };
