/* store-friends: BRING A FRIEND in the Almost Human Store (/etl-robot-store). 2026-12-21, Dr. O: "add a BRING A FRIEND link so a
   friend can go shopping with you".

   A visitor makes a private link (?friends=CODE). Everybody who opens it walks the store together: each browser calls this about once a
   second with where it is, and gets back where the others are and anything they typed. Only people with the link can see the group.

   POST { code, id, name, floor, x, z, yaw, say?, since? }
     -> { people: [{id, name, floor, x, z, yaw}], said: [{at, id, name, text}], full?: true }
   code  8 letters or numbers, made by the page.   id  the visitor's own random id.   say  a line of text to the group (200 characters).

   Kept in Netlify Blobs ('store_friends'), one key per person and one per line said, so two people never overwrite each other.
   Six people a group. A person not heard from for 20 seconds is left out. Same site only. Nothing is spoken; text only.
   Blobs reads are eventual, so the others can be a moment behind; how far behind on the live site was measured after it went up,
   and is written in the commit that added this, not assumed here. */
const { getStore, connectLambda } = require('@netlify/blobs');
const HOSTS = new Set(['emerging-tech-lab.com', 'www.emerging-tech-lab.com']);
const MAX_PEOPLE = 6, STALE_MS = 20000, MAX_SAID = 300;
const H = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' };
const json = (statusCode, o) => ({ statusCode, headers: H, body: JSON.stringify(o) });
const host = (v) => { try { return new URL(v).hostname.toLowerCase(); } catch (_) { return ''; } };
const clean = (v, n) => String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]+/g, ' ').trim().slice(0, n);
const num = (v, lo, hi) => { const n = Number(v); return Number.isFinite(n) ? Math.max(lo, Math.min(hi, n)) : 0; };

exports.handler = async function (event, _ctx, deps = {}) {
  if (event.httpMethod !== 'POST') return json(405, { error: 'method_not_allowed' });
  const h = event.headers || {};
  if (!deps.skipOrigin && !HOSTS.has(host(h.origin || h.Origin || '')) && !HOSTS.has(host(h.referer || h.Referer || ''))) return json(403, { error: 'same site only' });
  let b; try { b = JSON.parse(event.body || '{}'); } catch (_) { return json(400, { error: 'bad_json' }); }
  const code = String(b.code || ''), id = String(b.id || '');
  if (!/^[a-z0-9]{8}$/.test(code) || !/^[a-z0-9]{8,24}$/.test(id)) return json(400, { error: 'bad_code' });

  let store = deps.store;
  if (!store) { try { connectLambda(event); } catch (_) {} store = getStore('store_friends'); }
  const now = deps.now ? deps.now() : Date.now();

  const { blobs } = await store.list({ prefix: code + '/' });
  const keys = (blobs || []).map((x) => x.key);
  const memberKeys = keys.filter((k) => k.startsWith(code + '/m/'));
  const people = [];
  for (const k of memberKeys) {
    const p = await store.get(k, { type: 'json' }).catch(() => null);
    if (p && now - p.t < STALE_MS) people.push(p);
  }
  const me = code + '/m/' + id;
  const known = people.some((p) => p.id === id);
  if (!known && people.length >= MAX_PEOPLE) return json(200, { people, said: [], full: true });

  const mine = { id, name: clean(b.name, 24) || 'Friend', floor: clean(b.floor, 10), x: num(b.x, -60, 60), z: num(b.z, -60, 60), yaw: num(b.yaw, -100, 100), t: now };
  await store.setJSON(me, mine);

  const sayKeys = keys.filter((k) => k.startsWith(code + '/s/'));
  const text = clean(b.say, 200);
  if (text && sayKeys.length < MAX_SAID) {
    const k = code + '/s/' + String(now).padStart(14, '0') + '-' + id;
    await store.setJSON(k, { at: now, id, name: mine.name, text });
    sayKeys.push(k);
  }
  const since = num(b.since, 0, 1e14);
  const newer = sayKeys.filter((k) => Number(k.slice(code.length + 3, code.length + 17)) > since).sort().slice(-20);
  const said = [];
  for (const k of newer) { const s = await store.get(k, { type: 'json' }).catch(() => null); if (s) said.push(s); }

  const others = people.filter((p) => p.id !== id).map(({ id, name, floor, x, z, yaw }) => ({ id, name, floor, x, z, yaw }));
  return json(200, { people: others, said });
};
