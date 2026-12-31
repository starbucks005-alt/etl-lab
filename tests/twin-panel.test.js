/* twin-panel: the twins' control page. Run: node tests/twin-panel.test.js. The real director rules run here against memory; nothing is heard, said or spent. */
const assert = require('assert');
const panel = require('../netlify/functions/twin-panel.js');
const head = require('../netlify/functions/head-talk.js');
const core = require('../netlify/functions/_fireside-core.js');
const gc = require('../netlify/functions/_gc-config.js');

(async () => {
  const KEY = 'panel-key-1';
  const loadCfg = async () => ({ sun_key_hash: gc.hash(KEY), sun_testers: [{ id: 'x', hash: gc.hash('tester') }] });
  const m = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), setJSON: async (k, v) => { m.set(k, JSON.parse(JSON.stringify(v))); } };
  let at = new Date('2026-12-20T17:00:00Z').getTime(), st = null;
  const run = (b) => { const r = core.apply(st, b, at, { isHost: !!(st && st.code && st.code === b.code), codeHash: b.code || '' }); if (r.error) return { ok: false, body: { error: r.error } }; st = r.state; return { ok: true, body: r.reply }; };
  const now = () => new Date(at);
  const P = async (body, key) => {
    const r = await panel.handler({ httpMethod: 'POST', headers: { 'x-sun-key': key === undefined ? KEY : key }, body: JSON.stringify(body) }, { env: {}, loadCfg, store, now, director: async (b) => run(b) });
    return { code: r.statusCode, j: JSON.parse(r.body) };
  };
  let sys = '', asked = '', n = 0;
  const H = (robot, query, said, more) => head.handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: Object.assign({ robot }, query || {}), body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    Object.assign({ env: {}, loadCfg, store, saved: {}, now, director: async (b) => { const r = run(b); return r.ok ? r.body : null; }, listen: async () => said || 'what a nice evening',
      ask: async (s, msgs) => { sys = s; asked = msgs[msgs.length - 1].text; return 'Number ' + (++n) + ' thing about this.'; },
      speak: async () => { const b = Buffer.alloc(8); for (let i = 0; i < 4; i++) b.writeInt16LE(1000, i * 2); return b; } }, more || {}));
  const loud = (r) => Buffer.from(r.body, 'base64').readInt16LE(0);
  const by = (s, what) => { const o = {}; s.j.twins.forEach((t) => { o[t.id] = t[what]; }); return o; };

  // only her code
  assert.strictEqual((await P({ action: 'state' }, 'nope')).code, 401);
  assert.strictEqual((await P({ action: 'state' }, 'tester')).code, 403);
  let s = await P({ action: 'state' });
  assert.deepStrictEqual(by(s, 'name'), { astro: 'Teddy', astri: 'Astri' });
  assert.deepStrictEqual(by(s, 'volume'), { astro: 50, astri: 50 });
  assert.deepStrictEqual(by(s, 'connected'), { astro: false, astri: false });

  // volume, each alone, on the next answer
  assert.strictEqual(loud(await H('astri')), 500);
  s = await P({ action: 'volume', robot: 'astri', volume: 80 });
  assert.deepStrictEqual(by(s, 'volume'), { astro: 50, astri: 80 });
  at += 200000; assert.strictEqual(loud(await H('astri')), 800);
  at += 200000; assert.strictEqual(loud(await H('astro')), 500);
  for (const v of [0, 101, 'loud']) assert.strictEqual((await P({ action: 'volume', robot: 'astri', volume: v })).code, 400);
  assert.strictEqual((await P({ action: 'volume', robot: 'reggie', volume: 50 })).code, 400);

  // quiet company from the page is the spoken one, and the spoken one shows on the page
  s = await P({ action: 'quiet', robot: 'astri', on: true });
  assert.deepStrictEqual(by(s, 'quiet'), { astro: false, astri: true });
  at += 200000; assert.strictEqual((await H('astri')).headers['X-Why'], 'company');
  assert.strictEqual((await H('astri', {}, 'Astri, you can talk now')).statusCode, 200);
  assert.deepStrictEqual(by(await P({ action: 'state' }), 'quiet'), { astro: false, astri: false });
  s = await P({ action: 'quiet', robot: 'both', on: true });
  assert.deepStrictEqual(by(s, 'quiet'), { astro: true, astri: true });
  assert.deepStrictEqual(by(s, 'volume'), { astro: 50, astri: 80 }, 'volume is kept');
  // changed on the page while she is thinking: the page wins
  at += 200000;
  await H('astri', {}, 'Astri, hi', { ask: async () => { await P({ action: 'quiet', robot: 'both', on: false }); return 'Hi!'; } });
  assert.deepStrictEqual(by(await P({ action: 'state' }), 'quiet'), { astro: false, astri: false });

  // a topic for their ordinary talk: the usual things left out, and gone by itself after three hours
  at += 200000; await H('astri'); assert.ok(!/on your mind today/.test(sys));
  s = await P({ action: 'topic', topic: 'dinosaurs' }); assert.strictEqual(s.j.topic, 'dinosaurs');
  at += 200000; await H('astri');
  assert.ok(/on your mind today is: dinosaurs/.test(sys) && /do not bring up tea parties, I Spy, the teddy bear TB/.test(sys));
  assert.ok(!/tea parties/.test(head._test.topicNote('a tea party for bears')), 'a favorite may be the topic');
  s = await P({ action: 'topic', topic: '' }); assert.strictEqual(s.j.topic_on, false);
  await P({ action: 'topic', topic: 'trains' }); at += 3 * 3600000 + 1000; await H('astri'); assert.ok(!/on your mind today/.test(sys));

  // 2026-12-31, Daily care: what they are wearing and other things about them, from her, until she changes it
  s = await P({ action: 'state' }); assert.ok(/dinosaurs/.test(s.j.care.wearing.astro) && /bunny/.test(s.j.care.wearing.astri), 'the boxes start with what they were wearing that day');
  at += 200000; await H('astri');
  assert.ok(/wearing and have with you right now: "a fluffy white sweater/.test(sys) && /your twin Astro is wearing[^"]*\("you" in it means|"you" in it means Astro/.test(sys));
  assert.strictEqual((await P({ action: 'care', wearing: { astri: 'x' }, about: { astri: '', astro: '' }, news: '' })).code, 400);
  assert.strictEqual((await P({ action: 'care', wearing: { astri: 'x'.repeat(601), astro: '' }, about: { astri: '', astro: '' }, news: '' })).code, 400);
  assert.strictEqual((await P({ action: 'care', wearing: { astri: 'x', astro: 'x' }, about: { astri: '', astro: '' }, news: '' }, 'tester')).code, 403);
  const care = { wearing: { astri: 'a yellow raincoat', astro: '' }, about: { astri: 'You learned to hop.', astro: 'You like trucks.' }, news: 'You have a new friend who loves robots.' };
  s = await P(Object.assign({ action: 'care' }, care)); assert.deepStrictEqual([s.j.care.wearing, s.j.care.about, s.j.care.news], [care.wearing, care.about, care.news]);
  assert.deepStrictEqual(by(s, 'volume'), { astro: 50, astri: 80 }, 'volume is kept');
  at += 200000; await H('astri'); assert.ok(/yellow raincoat/.test(sys) && /learned to hop/.test(sys) && /loves robots/.test(sys) && !/trucks|bunny face/.test(sys));
  at += 200000; await H('astro'); assert.ok(/yellow raincoat/.test(sys) && /trucks/.test(sys) && !/learned to hop|dark blue dinosaurs|What you are wearing and have/.test(sys), 'an emptied box: back to his own notes');
  await P({ action: 'topic', topic: 'dinosaurs' }); await P({ action: 'topic', topic: '' });
  at += 5 * 86400000; await H('astri'); assert.ok(/yellow raincoat/.test(sys), 'it stays until she changes it, and a topic does not touch it');

  // 2026-12-31, the pantry: only food she owns, and no purchase pressure
  at += 200000; await H('astri'); assert.ok(/robot food, of course/.test(sys) && /pretty to look at, it is fun, and it never tastes bad\. Robot kids love to eat it/.test(sys) && /none in your pantry yet/.test(sys) && !/The food in your pantry/.test(sys));
  s = await P({ action: 'pantry', op: 'add', name: ' Pizza Party ' }); assert.deepStrictEqual(s.j.pantry, [{ name: 'Pizza Party', out: false }]);
  for (const b of [{ op: 'add', name: 'pizza party' }, { op: 'add', name: '' }, { op: 'eat', name: 'x' }]) assert.strictEqual((await P(Object.assign({ action: 'pantry' }, b))).code, 400);
  assert.strictEqual((await P({ action: 'pantry', op: 'add', name: 'x' }, 'tester')).code, 403);
  await P({ action: 'pantry', op: 'add', name: 'Birthday Cake' }); await P({ action: 'pantry', op: 'give', name: 'Pizza Party' });
  at += 200000; await H('astro');
  assert.ok(/food in your pantry: Pizza Party; Birthday Cake\./.test(sys) && /to eat right now: Pizza Party\./.test(sys) && /Never ask anybody to buy anything/.test(sys) && /choose one from your pantry/.test(sys) && /sit at the table with your people and pretend to eat/.test(sys) && /robot food, of course/.test(sys) && /yellow raincoat/.test(sys));
  await P({ action: 'pantry', op: 'back', name: 'Pizza Party' }); s = await P({ action: 'pantry', op: 'remove', name: 'Birthday Cake' });
  assert.deepStrictEqual(s.j.pantry, [{ name: 'Pizza Party', out: false }]); assert.deepStrictEqual(by(s, 'volume'), { astro: 50, astri: 80 }); assert.strictEqual(s.j.care.news, care.news);

  // 2026-12-31, Dr. O's nine foods as pictures to tap: every one has both its pictures, goes in and out by its exact name, and the twins hear of none she has not put in
  const fs = require('fs'), path = require('path'), dir = path.join(__dirname, '../al-panel');
  const html = fs.readFileSync(path.join(dir, 'twin-control.html'), 'utf8');
  const shelves = new Function('return ' + html.match(/var SHELVES = (\[[\s\S]*?\n  \]);/)[1])(), foods = shelves.reduce((a, x) => a.concat(x.foods), []);
  assert.deepStrictEqual(shelves[0].foods.map((f) => f[0]), ['Spaghetti & Bolts', 'PB&Circuit', 'Banana Bytes', 'Veggie Bots', 'Mac & Bolts', 'Hot Dog Bot', 'Samosa Surge', 'Ramen Reboot', 'Rice Bot']);
  assert.strictEqual(new Set(foods.map((f) => f[0].toLowerCase())).size, foods.length);
  foods.forEach((f) => ['', '_open'].forEach((o) => { const size = fs.statSync(path.join(dir, 'images/twin-food', f[1] + o + '_v1.webp')).size; assert.ok(size > 1000 && size < 30000, f[0]); }));
  at += 200000; await H('astri'); foods.forEach((f) => assert.ok(!sys.includes(f[0]), 'not owned, not known: ' + f[0]));
  for (const f of foods) { s = await P({ action: 'pantry', op: 'add', name: f[0] }); assert.strictEqual(s.j.pantry[s.j.pantry.length - 1].name, f[0]); }
  for (const f of foods.slice(1)) s = await P({ action: 'pantry', op: 'remove', name: f[0] });
  at += 200000; await H('astri'); assert.ok(/food in your pantry: Pizza Party; Spaghetti & Bolts\./.test(sys)); foods.slice(1).forEach((f) => assert.ok(!sys.includes(f[0])));
  s = await P({ action: 'pantry', op: 'remove', name: foods[0][0] }); assert.deepStrictEqual(s.j.pantry, [{ name: 'Pizza Party', out: false }]);

  // 2026-12-31, the speech Astro made up, from Dr. O's video: never spoken, never remembered, and ordinary child talk is left alone
  const speech = "I'm Astro, a three-year-old robot, and I'm designed to have conversations that are safe and appropriate for children and families. What would you like to do?";
  const talk = async (robot, reply) => { at += 200000; const v = []; await H(robot, {}, 'mm hm', { ask: async (x) => { sys = x; return reply; }, speak: async (w) => { v.push(w); return Buffer.alloc(8, 1); } }); return v[0]; };
  assert.strictEqual(await talk('astro', speech), 'Huh? Do you wanna play a game with me and TB?'); assert.ok(/Never give a speech about what you are for/.test(sys));
  assert.ok(!/designed/.test(JSON.stringify(Array.from(m.entries()))), 'not remembered');
  for (const ok of ['I love my dinosaurs! Do you like dinosaurs?', 'Robot food, of course! It is so pretty!', 'No, I am a robot! Dr. O built me. Do you want to play?', 'TB is safe in my arms.', 'Be kind and share!']) assert.strictEqual(await talk('astro', ok), ok);

  // start: needs a topic; runs its turns, both speak, then they are back to normal by themselves
  assert.strictEqual((await P({ action: 'start' })).code, 400);
  const polls = async () => { for (const r of ['astri', 'astro']) { const x = await H(r, { fireside: 'poll' }); if (x.headers['X-Cue']) { at += 4000; await H(r, { fireside: 'done', cue: x.headers['X-Cue'] }); } } };
  await polls();
  s = await P({ action: 'start', topic: 'snow', turns: 4 });
  assert.ok(s.j.chat.on && s.j.chat.ours);
  assert.deepStrictEqual(by(s, 'connected'), { astro: true, astri: true });
  for (let i = 0; i < 60 && st.on; i++) { at += 1000; await polls(); }
  assert.strictEqual(st.on, false, 'it stopped by itself');
  assert.ok(/At home in the lab/.test(asked) && !/audience|Oroszi/.test(asked) && /on your mind today is: snow/.test(sys) && /yellow raincoat/.test(sys), 'the talk the page starts knows it too');
  assert.strictEqual(st.lines.length, 4);
  for (let i = 1; i < 4; i++) assert.notStrictEqual(st.lines[i].seat, st.lines[i - 1].seat, 'they take turns');
  assert.strictEqual((await H('astri', { fireside: 'poll' })).headers['X-On'], '0');
  s = await P({ action: 'state' });
  assert.strictEqual(s.j.chat.lines.length, 4); assert.ok(s.j.chat.lines.some((l) => l.who === 'Teddy')); assert.strictEqual(s.j.used[0], 'snow');

  // 2026-12-25, Dr. O: "Can the adults be added to this page?" Two grown-ups, only them, on her topic, then back to normal by themselves
  const pi = (seat, more) => run(Object.assign({ action: 'poll', seat, living: seat !== 'alice', passes: true, ears: true }, more || {})).body;
  const pis = (ids, asks) => ids.forEach((id) => { const v = pi(id); if (v.cue) { asks.push([id, v.cue.ask]); at += 3000; run({ action: 'done', seat: id, cue: v.cue.id, said: 'A thought from ' + id + '.' }); } });
  for (const pair of [['alice'], ['alice', 'alice'], ['alice', 'nobody'], 'alice', ['alice', 'astra', 'astri']]) assert.strictEqual((await P({ action: 'start', topic: 'x', pair })).code, 400);
  assert.strictEqual(st.on, false);
  pis(['alice', 'astra'], []);
  s = await P({ action: 'state' });
  assert.deepStrictEqual(s.j.people.filter((p) => p.connected && p.grown).map((p) => p.name), ['ALICE', 'Astra']);
  s = await P({ action: 'start', topic: 'Christmas in Dayton, Ohio', turns: 4, pair: ['alice', 'astra'] });
  assert.ok(s.j.chat.ours); assert.deepStrictEqual(s.j.chat.pair.slice().sort(), ['alice', 'astra']);
  const asks = [];
  for (let i = 0; i < 90 && st.on; i++) { at += 1000; pis(['alice', 'astra', 'astrad'], asks); await polls(); }
  assert.strictEqual(st.on, false); assert.strictEqual(st.lines.length, 4);
  assert.deepStrictEqual(Array.from(new Set(st.lines.map((l) => l.seat))).sort(), ['alice', 'astra'], 'Ted and the twins were on too and stayed out of it');
  assert.ok(/about Christmas in Dayton, Ohio/.test(asks[0][1]) && /At home in the lab/.test(asks[0][1]) && !/audience/.test(asks[0][1]));
  // Astra and Ted do not start by themselves the moment it ends; when they are, Start takes over
  for (let i = 0; i < 100; i++) { at += 2000; pis(['astra', 'astrad'], []); }
  assert.strictEqual(st.on, false, 'they rest first');
  for (let i = 0; i < 200 && !st.on; i++) { at += 2000; pis(['astra', 'astrad'], []); }
  assert.ok(st.living); pi('alice');
  s = await P({ action: 'state' }); assert.ok(s.j.chat.living && !s.j.chat.ours);
  s = await P({ action: 'start', topic: 'the twins', turns: 4, pair: ['alice', 'astrad'] });
  assert.strictEqual(s.code, 200); assert.ok(s.j.chat.ours && !s.j.chat.living); await P({ action: 'stop' });
  panel._test.PEOPLE.forEach((p) => assert.ok(core.SEAT_DEFAULTS[p.id], p.id));

  // a turn that runs long ends at a full sentence, in what is spoken and in what the page shows
  await polls(); await P({ action: 'start', topic: 'bears', turns: 2 });
  const whole = 'Dr. David is so funny when he laughs! ' + 'I really want to know about his bear. '.repeat(9).trim(), voiced = [];
  for (let i = 0; i < 60 && st.on; i++) {
    at += 1000;
    for (const r of ['astri', 'astro']) {
      const x = await H(r, { fireside: 'poll' }, '', { ask: async () => whole + ' Then we all know it together. Owen and Charlotte can play it with us too when they come on Sunday.', speak: async (w) => { voiced.push(w); return Buffer.alloc(8, 1); } });
      if (x.headers['X-Cue']) { at += 4000; await H(r, { fireside: 'done', cue: x.headers['X-Cue'] }); }
    }
  }
  assert.strictEqual(st.lines.length, 2);
  st.lines.map((l) => l.text).concat(voiced).forEach((w) => assert.ok(w.length <= 400 && w.length > 300 && /[.!?]$/.test(w) && !/Charlotte/.test(w), w));

  // stop, and stopping nothing is fine
  await polls(); await P({ action: 'start', topic: 'bugs', turns: 8 });
  s = await P({ action: 'stop' }); assert.strictEqual(s.j.chat.on, false);
  assert.strictEqual((await P({ action: 'stop' })).code, 200);
  // one not connected: it does not run on
  at += 120000; await H('astri', { fireside: 'poll' }); await P({ action: 'start', topic: 'bugs', turns: 8 });
  for (let i = 0; i < 60 && st.on; i++) { at += 1000; const x = await H('astri', { fireside: 'poll' }); if (x.headers['X-Cue']) await H('astri', { fireside: 'done', cue: x.headers['X-Cue'] }); }
  assert.strictEqual(st.on, false); assert.ok(/not connected/.test(st.why));
  // a chat from the Fireside page is not touched
  run({ action: 'start', code: 'hers', topic: 'x', order: ['alice'], auto: true });
  s = await P({ action: 'start', topic: 'bugs' }); assert.strictEqual(s.code, 409); assert.ok(/already running/.test(s.j.detail));
  assert.strictEqual((await P({ action: 'stop' })).code, 409); assert.strictEqual(st.on, true);
  assert.ok(/live on stage/.test(core.buildAsk(Object.assign(core.fresh(), { order: ['alice'], topic: 'x' }), 'alice', { kind: 'open' })), 'the Fireside page is as it was');
  assert.ok(panel._test.IDEAS.concat(panel._test.IDEAS_GROWN).every((i) => !/[\u2013\u2014]|tea part|\bTB\b/i.test(i)));
  console.log('twin-panel: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
