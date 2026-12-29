// The companion box's story library: only whole recordings are offered, a buyer picks with the code on the card, the box gets exactly those, and the recordings are never changed.
// Run: node tests/story-box.test.js      The sound is real: the companions' own introductions, joined the way the recorder joins its pieces.
const assert = require('assert'), fs = require('fs'), path = require('path'), crypto = require('crypto');
const box = require('../netlify/functions/story-box.js');
const units = require('../netlify/functions/_robot-units.js');
const unitsFn = require('../netlify/functions/robot-units.js');
const { clean } = require('../netlify/functions/_mp3-clean.js');
const gc = require('../netlify/functions/_gc-config.js');
const bio = (n) => fs.readFileSync(path.join(__dirname, '../good-company/audio', n + '-bio.mp3'));
const mem = () => { const m = new Map(); return { m, get: async (k, o) => { const v = m.get(k); if (v === undefined) return null; return o && o.type === 'json' ? JSON.parse(v) : v; }, set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, JSON.stringify(v)); }, list: async ({ prefix }) => ({ blobs: [...m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) }) }; };

(async () => {
  // the sound
  const pack = Buffer.concat([bio('reggie'), bio('biscuit'), bio('mochi')]);
  const c = clean(pack), alone = ['reggie', 'biscuit', 'mochi'].map((n) => clean(bio(n)));
  assert.strictEqual(c.junk, 0); assert.ok(Math.abs(c.seconds - alone.reduce((n, x) => n + x.seconds, 0)) < 0.3, 'as long as its pieces together');
  assert.strictEqual(clean(c.audio).seconds, c.seconds, 'cleaning twice changes nothing');
  assert.ok(clean(Buffer.concat([pack.subarray(0, 100000), crypto.randomBytes(9000), pack.subarray(120000)])).junk > 4000, 'damage shows');
  const half = clean(pack, 10); assert.ok(half.seconds >= 10 && half.seconds < 10.1);

  const KEY = 'home', rec = mem(), mine = mem(), unitStore = mem();
  const lib = { series: [
    { id: 'dogs', title: 'The Dogs', companion: 'Reggie', episodes: [{ n: 1, id: 'trash', title: 'The Great Trash Can Mystery' }, { n: 2, id: 'ferry', title: 'The ferry' }, { n: 3, id: 'soon', title: 'Not recorded' }] },
    { id: 'alice', title: 'A.L.I.C.E.', episodes: [{ n: 1, id: 'saga', title: 'The saga' }] },
    { id: 'kit', title: 'Kit', episodes: [{ n: 1, id: 'held', title: 'Held', hold: true }, { n: 2, id: 'later', title: 'Later', from: '2027-01-08' }, { n: 3, id: 'broken', title: 'Broken' }] }] };
  const put = (id, v, b) => rec.m.set('ep-' + id.replace('/', '-') + '_v' + v, b);
  put('dogs/trash', 2, pack); put('dogs/ferry', 1, bio('reggie')); put('alice/saga', 1, bio('alice')); put('kit/held', 1, bio('nora')); put('kit/later', 1, bio('nora')); put('kit/broken', 1, crypto.randomBytes(50000));
  await rec.setJSON('index', { ids: { 'dogs/trash': 2, 'dogs/ferry': 1, 'alice/saga': 1, 'kit/held': 1, 'kit/later': 1, 'kit/broken': 1 }, skipped: { 'alice/saga': { n: 11, who: ['narrator'] } } });
  const before = [...rec.m].map(([k, v]) => k + crypto.createHash('sha256').update(v).digest('hex')).join();
  let now = Date.parse('2026-12-30T17:00:00Z');                            // noon in Ohio
  const deps = () => ({ stores: { recordings: rec, mine }, unitStore, library: lib, now: () => now, env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY), sun_testers: [{ id: 'x', hash: gc.hash('tester') }] }) });
  const call = async (method, q, body, headers) => { const r = await box.handler({ httpMethod: method, headers: headers || {}, queryStringParameters: q || {}, body: body ? JSON.stringify(body) : '' }, deps()); let j = null; try { j = JSON.parse(r.body); } catch (_) {} return Object.assign(r, { j }); };
  const get = (q, h) => call('GET', q, null, h), post = (b, h) => call('POST', null, b, h);

  // what a visitor sees
  const cat = (await get({ catalog: 1 })).j;
  assert.deepStrictEqual(cat.series.map((s) => s.episodes.map((e) => e.id)), [['dogs/trash', 'dogs/ferry']], 'not: unrecorded, parts left out, held back, not out yet, damaged');
  assert.ok(!/sha|script/.test(JSON.stringify(cat)));
  const smp = await get({ sample: 'dogs/trash' }); assert.strictEqual(smp.statusCode, 200); assert.ok(clean(Buffer.from(smp.body, 'base64')).seconds < 30.1);
  for (const id of ['alice/saga', 'kit/held', '../x', 'dogs/soon']) assert.strictEqual((await get({ sample: id })).statusCode, 404);

  // the 3D store's try-it page: only the story named in store_full plays whole, a piece at a time
  lib.store_full = ['dogs/trash', 'kit/held', 'alice/saga'];
  assert.deepStrictEqual((await get({ catalog: 1 })).j.series[0].episodes.map((e) => !!e.full), [true, false]);
  for (const id of ['dogs/ferry', 'kit/held', 'alice/saga', 'dogs/soon', '../x']) assert.strictEqual((await get({ play: id })).statusCode, 404, id + ' is not given out whole');
  const p1 = await get({ play: 'dogs/trash' }), size = Number(p1.headers['Content-Range'].split('/')[1]); assert.strictEqual(p1.statusCode, 206); assert.ok(Buffer.from(p1.body, 'base64').length <= 1000000);
  let whole = Buffer.alloc(0); while (whole.length < size) { const r = await get({ play: 'dogs/trash' }, { range: 'bytes=' + whole.length + '-' }); assert.ok(r.headers['Content-Range'].startsWith('bytes ' + whole.length + '-')); whole = Buffer.concat([whole, Buffer.from(r.body, 'base64')]); }
  assert.strictEqual(clean(whole).seconds, c.seconds);
  const two = await get({ play: 'dogs/trash' }, { range: 'bytes=0-1' }); assert.strictEqual(two.headers['Content-Range'], 'bytes 0-1/' + size);
  assert.strictEqual((await get({ play: 'dogs/trash' }, { range: 'bytes=' + size + '-' })).statusCode, 416);
  lib.store_full = []; assert.strictEqual((await get({ play: 'dogs/trash' })).statusCode, 404, 'taken off the list, it stops at once');

  // Dr. O makes a box and its code
  const own = { 'x-sun-key': KEY };
  const made = JSON.parse((await unitsFn.handler({ httpMethod: 'POST', headers: own, body: JSON.stringify({ action: 'make', robot: 'box' }) }, Object.assign(deps(), { knows: () => false, now: () => new Date(now) }))).body);
  assert.ok(/^box-/.test(made.id));
  assert.strictEqual((await post({ action: 'make_code', id: made.id })).statusCode, 401);
  assert.strictEqual((await post({ action: 'make_code', id: made.id }, { 'x-sun-key': 'tester' })).statusCode, 403);
  const code = (await post({ action: 'make_code', id: made.id }, own)).j.code;
  assert.ok(/^[a-z0-9]{8}-[a-z0-9]{6}$/.test(code)); assert.ok(![...mine.m.values()].some((v) => String(v).includes(code)), 'the code itself is not kept');
  const chk = (await get({ check: 1 }, own)).j.episodes; const by = Object.fromEntries(chk.map((e) => [e.id, e]));
  assert.strictEqual((await get({ check: 1 })).statusCode, 401);
  assert.ok(by['dogs/trash'].whole && by['dogs/trash'].offered && by['alice/saga'].whole && !by['alice/saga'].offered && by['alice/saga'].left_out === 11 && !by['kit/broken'].whole && !by['dogs/soon'].recorded);

  // the box, before anything is picked
  const rh = { 'x-robot-id': made.id, 'x-robot-key': made.key };
  assert.strictEqual((await get({ list: 1 })).statusCode, 401); assert.strictEqual((await get({ list: 1 }, { 'x-robot-id': made.id, 'x-robot-key': 'rk_' + '0'.repeat(48) })).statusCode, 401);
  assert.ok(/^go=0\nwait=1800\nend=0\n$/.test((await get({ list: 1 }, rh)).body));
  assert.strictEqual((await get({ get: 'dogs/trash', v: 2 }, rh)).statusCode, 404, 'nothing is sent that was not picked');

  // the buyer picks
  assert.strictEqual((await post({ action: 'save', code: code.slice(0, -1) + (code.endsWith('2') ? '3' : '2'), picks: ['dogs/trash'] })).statusCode, 401);
  let v = (await post({ action: 'save', code: ' ' + code.toUpperCase().replace('-', '') + ' ', picks: ['dogs/trash', 'alice/saga', 'nope'], follow: ['dogs'], zone: 'America/New_York' })).j;
  assert.deepStrictEqual(v.picks, ['dogs/trash']); assert.deepStrictEqual(v.on_box, []);
  let list = (await get({ list: 1 }, rh)).body; assert.ok(/^go=0/.test(list), 'noon: it waits for the night');
  now = Date.parse('2026-12-31T07:30:00Z'); list = (await get({ list: 1 }, rh)).body; assert.ok(/^go=1/.test(list), 'half past two at night in Ohio');
  const row = list.split('\n')[2].split('|'); assert.strictEqual(row[1], 'dogs/trash'); assert.ok(/\nend=1\n$/.test(list));

  // the box downloads it in pieces, and it is whole
  let got = Buffer.alloc(0); while (got.length < Number(row[3])) { const r = await get({ get: row[1], v: row[2], from: String(got.length) }, rh); assert.strictEqual(r.statusCode, 200); got = Buffer.concat([got, Buffer.from(r.body, 'base64')]); }
  assert.strictEqual(crypto.createHash('sha256').update(got).digest('hex'), row[4]); assert.ok(got.equals(c.audio));
  assert.strictEqual((await get({ get: 'dogs/trash', v: 1 }, rh)).statusCode, 409); assert.strictEqual((await get({ get: 'dogs/ferry', v: 1 }, rh)).statusCode, 404);
  const chose = mine.m.get('box/' + made.id);
  await post({ action: 'report', have: ['dogs/trash:2', 'bad'], free_mb: 14000 }, rh);
  assert.strictEqual(mine.m.get('box/' + made.id), chose, 'a report from the box never touches what the buyer chose');
  v = (await post({ action: 'open', code })).j; assert.deepStrictEqual(v.on_box, ['dogs/trash']); assert.strictEqual(v.seen_minutes, 0);

  // a new episode comes out in a series they follow: it is added. One they left alone before stays off.
  put('dogs/soon', 1, bio('mochi')); const ix = JSON.parse(rec.m.get('index')); ix.ids['dogs/soon'] = 1; await rec.setJSON('index', ix);
  list = (await get({ list: 1 }, rh)).body; assert.ok(/dogs\/soon/.test(list) && !/dogs\/ferry/.test(list));
  now = Date.parse('2027-01-08T12:00:00Z'); assert.ok((await get({ catalog: 1 })).j.series.some((s) => s.episodes.some((e) => e.id === 'kit/later')), 'a story with a day on it comes out that day');

  // send it now, in the daytime, and it stops asking once the box has it
  v = (await post({ action: 'save', code, picks: ['dogs/trash', 'dogs/ferry'], now: true })).j; assert.strictEqual(v.now, true); assert.deepStrictEqual(v.follow, []);
  assert.ok(/^go=1\nwait=600/.test((await get({ list: 1 }, rh)).body));
  await post({ action: 'report', have: ['dogs/trash:2', 'dogs/ferry:1'] }, rh);
  assert.ok(/^go=0/.test((await get({ list: 1 }, rh)).body));

  // guessing the code
  const wrong = code.slice(0, 9) + 'zzzzzz'; for (let i = 0; i < 10; i++) await post({ action: 'open', code: wrong });
  assert.strictEqual((await post({ action: 'open', code })).statusCode, 429); now += 3600001; assert.strictEqual((await post({ action: 'open', code })).statusCode, 200);
  // a box that is switched off
  const u = JSON.parse(unitStore.m.get('unit/' + made.id)); u.off = true; await unitStore.setJSON('unit/' + made.id, u);
  assert.strictEqual((await post({ action: 'open', code })).statusCode, 403); assert.strictEqual((await get({ list: 1 }, rh)).statusCode, 403);

  for (const k of ['ep-dogs-soon_v1']) rec.m.delete(k);
  const ix2 = JSON.parse(rec.m.get('index')); delete ix2.ids['dogs/soon']; await rec.setJSON('index', ix2);
  assert.strictEqual([...rec.m].map(([k, x]) => k + crypto.createHash('sha256').update(x).digest('hex')).join(), before, 'the recordings were only read');
  console.log('story box: whole stories only, picked with the card\'s code, delivered whole, recordings untouched');
})().catch((e) => { console.error(e); process.exit(1); });
