/* robot-units: Dr. O makes, lists and switches off the robots that are sold, 2026-12-29. See _robot-units.js for what an ID and a key are.

   POST, header x-sun-key (the home access code, the owner's only; a tester's code is refused)
     {action:'make', robot:'astri'}   -> {id, key}   THE KEY IS SHOWN THIS ONCE. Both go into that board's secrets.h.
     {action:'make', robot:'astro', with:'astri-7k2m9q4x'}   a robot who lives with one already made, so the two know each other. One of each character to a home.
     {action:'new_key', id}           -> {id, key}   the old key stops working. Shown this once.
     {action:'off', id} or {action:'on', id}         for a robot that is lost, stolen or sent back. It takes up to a minute to reach every server.
     {action:'list'}                  -> {robots:[{id, robot, home, made_at, off}]}   never a key or its fingerprint
   A robot can be made only of a character that head-talk.js can already speak as, so an ID is never given to a robot that would have no voice.
   One exception, {action:'make', robot:'box'}: a companion box, where the buyer chooses who is in it. */
const sun = require('./_sun.js');
const units = require('./_robot-units.js');

const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type, x-sun-key', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
const json = (statusCode, o) => ({ statusCode, headers: Object.assign({ 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, CORS), body: JSON.stringify(o) });

exports.handler = async (event, deps = {}) => {
  if (event.httpMethod === 'OPTIONS') return { statusCode: 204, headers: CORS, body: '' };
  if (event.httpMethod !== 'POST') return json(405, { error: 'post_only' });
  const a = await sun.authorized(event, deps.env, deps.loadCfg);
  if (!a.ok) return json(a.code, { error: a.error });
  if (a.who !== 'owner') return json(403, { error: 'owner_only' });

  let body;
  try { body = JSON.parse(event.body || '{}') || {}; } catch (_) { return json(400, { error: 'bad_json' }); }
  const now = (deps.now ? deps.now() : new Date()).toISOString();
  try {
    const store = deps.unitStore || await units.openStore(event);

    if (body.action === 'list') {
      const l = await store.list({ prefix: units.PREFIX });
      const all = await Promise.all((l.blobs || []).map((b) => store.get(b.key, { type: 'json' })));
      return json(200, { robots: all.filter(Boolean).map((r) => ({ id: r.id, robot: r.robot, home: r.home, made_at: r.made_at, off: !!r.off })).sort((x, y) => (x.made_at < y.made_at ? 1 : -1)) });
    }

    if (body.action === 'make') {
      const robot = String(body.robot || '').toLowerCase();
      const knows = deps.knows || require('./head-talk.js').knows;
      if (robot !== 'box' && !knows(robot)) return json(404, { error: 'unknown_robot', detail: 'This character has no words or no voice for a board yet.' });
      let mates = [];
      if (body.with) {
        const other = units.ID.test(String(body.with)) ? await store.get(units.PREFIX + body.with, { type: 'json' }) : null;
        if (!other) return json(404, { error: 'unknown_id' });
        const l = await store.list({ prefix: units.PREFIX });
        mates = (await Promise.all((l.blobs || []).map((b) => store.get(b.key, { type: 'json' })))).filter((r) => r && r.home === other.home);
        if (mates.some((r) => r.robot === robot)) return json(409, { error: 'already_in_that_home' });
      }
      let id = units.newId(robot);
      while (await store.get(units.PREFIX + id, { type: 'json' })) id = units.newId(robot);
      const key = units.newKey();
      await store.setJSON(units.PREFIX + id, { id, robot, home: mates.length ? mates[0].home : id, mates: mates.map((r) => r.robot), key_hash: units.fingerprint(key), made_at: now, off: false });
      await Promise.all(mates.map((r) => store.setJSON(units.PREFIX + r.id, Object.assign({}, r, { mates: r.mates.concat([robot]) }))));
      return json(200, { id, key });
    }

    const id = String(body.id || '').toLowerCase();
    const rec = units.ID.test(id) ? await store.get(units.PREFIX + id, { type: 'json' }) : null;
    if (!['new_key', 'off', 'on'].includes(body.action)) return json(400, { error: 'unknown_action' });
    if (!rec) return json(404, { error: 'unknown_id' });
    if (body.action === 'new_key') {
      const key = units.newKey();
      await store.setJSON(units.PREFIX + id, Object.assign({}, rec, { key_hash: units.fingerprint(key), key_at: now }));
      return json(200, { id, key });
    }
    await store.setJSON(units.PREFIX + id, Object.assign({}, rec, { off: body.action === 'off' }));
    return json(200, { id, off: body.action === 'off' });
  } catch (_) { return json(503, { error: 'store_unavailable' }); }
};
