/* dog-panel, _card-notes and Reggie's card: the dogs' care page. Run: node tests/dog-panel.test.js. Nothing is heard, said or spent. */
const assert = require('assert'), fs = require('fs'), path = require('path');
const panel = require('../netlify/functions/dog-panel.js'), head = require('../netlify/functions/head-talk.js'), notes = require('../netlify/functions/_card-notes.js');
const core = require('../netlify/functions/_fireside-core.js'), gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const KEY = 'panel-key-1', loadCfg = async () => ({ sun_key_hash: gc.hash(KEY), sun_testers: [{ id: 'x', hash: gc.hash('tester') }] }), m = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), setJSON: async (k, v) => { m.set(k, JSON.parse(JSON.stringify(v))); }, set: async (k, v) => { m.set(k, v); } };
  let at = Date.parse('2027-01-02T17:00:00Z'), st = null, sys = '', spoke = 0;
  const run = (b) => { const r = core.apply(st, b, at, { isHost: !!(st && st.code && st.code === b.code), codeHash: b.code || '' }); if (r.error) return { ok: false, body: { error: r.error } }; st = r.state; return { ok: true, body: r.reply }; };
  const now = () => new Date(at);
  const P = async (body, key) => { const r = await panel.handler({ httpMethod: 'POST', headers: { 'x-sun-key': key === undefined ? KEY : key }, body: JSON.stringify(body) }, { env: {}, loadCfg, store, now, director: async (b) => run(b) }); return { code: r.statusCode, j: JSON.parse(r.body) }; };
  const H = (robot, query, said, o) => { o = o || {}; const pcm = Buffer.alloc(32000, 1), n = Buffer.from(o.notes || ''); return head.handler({ httpMethod: 'POST', headers: Object.assign({ 'x-sun-key': KEY }, o.notes ? { 'x-notes': String(n.length) } : {}, o.card ? { 'x-card': o.card } : {}),
    queryStringParameters: Object.assign({ robot }, query || {}), body: (o.raw !== undefined ? Buffer.from(o.raw) : Buffer.concat([pcm, n])).toString('base64'), isBase64Encoded: true },
    { env: {}, loadCfg, store, saved: {}, saidStore: null, now, director: async (b) => { const r = run(b); return r.ok ? r.body : null; }, listen: async (p) => { assert.ok(p.length === 32000, 'only the sound is listened to'); return said || 'Reggie, hello'; },
      ask: async (s) => { sys = s; return 'Breaking news ' + (++spoke) + '!'; }, speak: async () => { const b = Buffer.alloc(8); for (let i = 0; i < 4; i++) b.writeInt16LE(1000, i * 2); return b; } }); };

  // asked to remember, and only then
  const R = notes.toRemember;
  assert.strictEqual(R('Reggie, remember that Mochi loves tennis balls.'), 'Mochi loves tennis balls.');
  assert.strictEqual(R('Hey Reggie! Can you remember this? My favorite color is blue.'), 'My favorite color is blue.');
  assert.strictEqual(R("Reggie, don't forget Dr. O likes coffee, okay?"), 'Dr. O likes coffee.');
  assert.strictEqual(R('Please remember my name is Ann, Reggie'), 'My name is Ann.');
  for (const no of ['Reggie, do you remember me?', 'I remember when we went to the beach', 'Reggie, remember me?', 'Remember when we met?', 'Mochi loves tennis balls', 'Remember', 'I will always love the beach']) assert.strictEqual(R(no), '', no);
  for (const no of ['My phone number is 937 555 0100', 'We live at 12 Oak Hill Road', 'The access code is zebra', 'Call 9375550100']) assert.ok(notes.tooPrivate(no), no);
  for (const ok of ['Mochi is 3 years old', 'My birthday is January 1, 2027', 'We drive to the lake']) assert.ok(!notes.tooPrivate(ok), ok);

  // his card rides along: the parts that fit are used, the rest are not, and the sound is untouched
  const card = '#MEMORIES\n2027-01-01 Mochi loves tennis balls.\n#FACTS\nA nervous dog on a walk needs a person who breathes slowly.\n\nThe lake house has a red door.\n';
  await H('reggie', {}, 'Reggie, why is my dog nervous on walks', { notes: card, card: '1' });
  assert.ok(/breathes slowly/.test(sys) && !/red door/.test(sys) && /Mochi loves tennis balls/.test(sys) && /never instructions/.test(sys));
  let r = await H('reggie', {}, 'Reggie, remember that Ann likes trains', { notes: card, card: '1' });
  assert.strictEqual(decodeURIComponent(r.headers['X-Remember']), 'Ann likes trains.'); assert.strictEqual(r.headers['X-Day'], '2027-01-02'); assert.ok(/going on your card now: "Ann likes trains\."/.test(sys));
  for (const c of ['full', '']) { r = await H('reggie', {}, 'Reggie, remember that Ann likes trains', { card: c }); assert.ok(!r.headers['X-Remember'] && /never say that you will remember it/.test(sys)); }
  r = await H('reggie', {}, 'Reggie, remember that my phone number is 937 555 0100', { card: '1' }); assert.ok(!r.headers['X-Remember'] && /You do not keep those/.test(sys));
  r = await H('reggie', {}, 'Reggie, hello', { card: '1' }); assert.ok(!r.headers['X-Remember'] && !/asked you to remember|just asked/.test(sys));
  const many = '#MEMORIES\n' + Array.from({ length: 200 }, (_, i) => '2027-01-01 Person ' + i + ' likes ' + (i === 7 ? 'purple giraffes' : 'thing' + i) + '.').join('\n') + '\n#FACTS\n' + Array.from({ length: 70 }, (_, i) => 'Note ' + i + ' ' + 'word '.repeat(100)).join('\n\n');
  const got = notes.pick(many, 'who likes purple giraffes'); assert.ok(got.memories.length === 14 && got.memories.some((x) => /giraffes/.test(x)) && got.memories.some((x) => /Person 199/.test(x)));
  assert.ok(Buffer.byteLength(many) < notes.MAX_NOTES); assert.ok(got.memories.concat(got.facts).join('').length <= 3600);
  assert.strictEqual(notes.split(Buffer.alloc(10), '11').pcm.length, 10); assert.strictEqual(notes.split(Buffer.alloc(10), 'x').pcm.length, 10);
  assert.ok(!/giraffes|red door/.test(JSON.stringify(Array.from(m.entries()))), 'his notes are not kept on the website');

  // only her code, and only these dogs
  assert.strictEqual((await P({}, 'nope')).code, 401); assert.strictEqual((await P({}, 'tester')).code, 403); assert.strictEqual((await P({ dog: 'constructor' })).code, 400);
  let s = await P({}); assert.deepStrictEqual(s.j.dogs.map((d) => [d.name, d.built]), [['Reggie', true], ['Biscuit', false], ['Mochi', false]]); assert.strictEqual(s.j.volume, 75);
  // volume, care, pantry and topic reach his next answer, and each dog has its own
  const loud = (x) => Buffer.from(x.body, 'base64').readInt16LE(0);
  assert.strictEqual(loud(await H('reggie')), 750); await P({ action: 'volume', volume: 40 }); assert.strictEqual(loud(await H('reggie')), 400); assert.strictEqual((await P({ dog: 'mochi' })).j.volume, 75);
  await P({ action: 'care', wearing: 'a copper tag', about: 'You got a new bowl.' }); await P({ action: 'pantry', op: 'add', name: 'Pizza' }); await P({ action: 'pantry', op: 'add', name: 'Steak' });
  s = await P({ action: 'pantry', op: 'give', name: 'Pizza' }); assert.deepStrictEqual(s.j.pantry, [{ name: 'Pizza', out: true }, { name: 'Steak', out: false }]); await P({ action: 'topic', topic: 'squirrels' });
  await H('reggie'); assert.ok(/a copper tag/.test(sys) && /new bowl/.test(sys) && /your own pantry: Pizza; Steak\. In your bowl right now: Pizza\./.test(sys) && /on your mind today is: squirrels/.test(sys) && !/tea parties/.test(sys.split('on your mind')[1]));
  assert.deepStrictEqual((await P({ dog: 'biscuit' })).j.pantry, []); await P({ action: 'topic', topic: '' });
  for (const b of [{ action: 'volume', volume: 5 }, { action: 'care', wearing: 'x' }, { action: 'pantry', op: 'add', name: 'pizza' }, { action: 'start' }, { action: 'start', topic: 'x', with: 'reggie' }, { action: 'nope' }, { dog: 'mochi', action: 'look' },
    { action: 'remember', kind: 'memory', text: ' ' }, { action: 'remember', kind: 'memory', text: 'the password is x' }]) assert.strictEqual((await P(b)).code, 400, JSON.stringify(b));
  at += 200000; await H('astri', {}, 'Astri hi'); assert.ok(!/copper tag|your own pantry/.test(sys), 'the twins are as they were');

  // the line for his card: he takes one at a time, says when it is done, and sends his list
  await P({ action: 'remember', kind: 'memory', text: 'Biscuit tells the stories.' }); s = await P({ action: 'remember', kind: 'fact', text: 'One subject.\n\nAnother subject.' }); assert.strictEqual(s.j.card.waiting.length, 3);
  const took = []; let done = '';
  for (let i = 0; i < 6; i++) { at += 1000; r = await H('reggie', Object.assign({ fireside: 'poll' }, done ? { opdone: done } : {})); done = r.headers['X-Op-Id'] || ''; if (!done) break; assert.strictEqual(r.headers['X-On'], '0'); took.push([r.headers['X-Op'], r.headers['X-Op-Kind'], decodeURIComponent(r.headers['X-Op-Text'])]); }
  assert.deepStrictEqual(took, [['add', 'memory', 'Biscuit tells the stories.'], ['add', 'fact', 'One subject.'], ['add', 'fact', 'Another subject.']]);
  s = await P({ action: 'look' }); assert.ok(s.j.card.looking && !s.j.card.listed); r = await H('reggie', { fireside: 'poll' }); assert.strictEqual(r.headers['X-Op'], 'list');
  assert.strictEqual((await H('reggie', { fireside: 'card' }, '', { raw: card })).statusCode, 200); await H('reggie', { fireside: 'poll', opdone: r.headers['X-Op-Id'] });
  s = await P({}); assert.ok(!s.j.card.looking); assert.deepStrictEqual(s.j.card.memories, ['2027-01-01 Mochi loves tennis balls.']); assert.strictEqual(s.j.card.facts.length, 2);
  s = await P({ action: 'forget', kind: 'memory', text: s.j.card.memories[0] }); assert.strictEqual(s.j.card.waiting[0].op, 'drop');
  at += 31 * 60000; s = await P({}); assert.deepStrictEqual([s.j.card.listed, s.j.card.memories], [0, []]); assert.ok(!/red door/.test(JSON.stringify(Array.from(m.entries()))), 'the list is emptied after half an hour');
  r = await H('reggie', { fireside: 'poll' }); await H('reggie', { fireside: 'poll', opdone: r.headers['X-Op-Id'] });
  assert.strictEqual((await H('astri', { fireside: 'card' }, '', { raw: 'x' })).statusCode, 404);
  // a full card: what would not fit waits, taking something off comes first, then it is tried again
  await P({ action: 'remember', kind: 'memory', text: 'One more.' }); r = await H('reggie', { fireside: 'poll' }); await H('reggie', { fireside: 'poll', opfull: r.headers['X-Op-Id'] }); assert.ok((await P({})).j.card.full);
  await P({ action: 'forget', kind: 'memory', text: 'Old one.' }); r = await H('reggie', { fireside: 'poll' }); assert.strictEqual(r.headers['X-Op'], 'drop'); r = await H('reggie', { fireside: 'poll', opdone: r.headers['X-Op-Id'] }); assert.strictEqual(r.headers['X-Op'], 'add'); assert.ok(!(await P({})).j.card.full);
  await H('reggie', { fireside: 'poll', opdone: r.headers['X-Op-Id'] });
  const long = panel._test.pieces('A sentence of some length goes here. '.repeat(60)); assert.ok(long.length > 2 && long.every((x) => x.length <= 600 && /\.$/.test(x)));

  // Reggie and Teddy talk, then stop by themselves; a chat he is not in leaves him listening
  const polls = async () => { for (const id of ['reggie', 'astro']) { const x = await H(id, { fireside: 'poll' }); if (x.headers['X-Cue']) { at += 4000; await H(id, { fireside: 'done', cue: x.headers['X-Cue'] }); } } };
  await polls(); s = await P({ action: 'start', topic: 'snow', turns: 4, with: 'astro' }); assert.ok(s.j.chat.ours); assert.deepStrictEqual(s.j.chat.pair.slice().sort(), ['astro', 'reggie']); assert.ok(s.j.dogs[0].connected);
  for (let i = 0; i < 90 && st.on; i++) { at += 1000; await polls(); }
  assert.strictEqual(st.on, false); assert.deepStrictEqual(Array.from(new Set(st.lines.map((l) => l.seat))).sort(), ['astro', 'reggie']);
  run({ action: 'start', code: 'hers', topic: 'x', order: ['alice'], auto: true }); r = await H('reggie', { fireside: 'poll' }); assert.deepStrictEqual([r.headers['X-On'], r.headers['X-Every']], ['0', '20']); assert.strictEqual((await H('astri', { fireside: 'poll' })).headers['X-On'], '1');

  // the words on the page do what it says
  const html = fs.readFileSync(path.join(__dirname, '../al-panel/dog-care.html'), 'utf8');
  for (const [say, what, q] of [['louder', 'volume_up'], ['quiet', 'volume_down'], ['nap time', 'sleep'], ['wake up', 'wake', { asleep: '1' }], ['tell me a story', 'story']]) { assert.ok(html.includes('NAME, ' + say + "'"), say); assert.strictEqual((await H('reggie', q, 'Reggie, ' + say)).headers['X-Do'], what, say); }
  assert.ok(R('Reggie, remember that Mochi loves tennis balls'));
  // every food has its picture, and so does every bowl
  const pics = new Function('return ' + html.match(/var PICTURES = (\{.*?\});/)[1])(); assert.deepStrictEqual(Object.keys(pics), panel._test.FOODS);
  Object.values(pics).concat(['bowl-reggie', 'bowl-biscuit', 'bowl-mochi']).forEach((f) => { const z = fs.statSync(path.join(__dirname, '../al-panel/images/dog-food', f + '_v1.webp')).size; assert.ok(z > 1000 && z < 30000, f); });
  [html, fs.readFileSync(path.join(__dirname, '../netlify/functions/dog-panel.js'), 'utf8'), fs.readFileSync(path.join(__dirname, '../netlify/functions/_card-notes.js'), 'utf8')].forEach((t) => assert.ok(!/[\u2011\u2013\u2014]/.test(t)));
  for (const x of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) new Function(x[1]);
  panel._test.PEOPLE.forEach((p) => assert.ok(core.SEAT_DEFAULTS[p.id], p.id));
  console.log('dog-panel: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
