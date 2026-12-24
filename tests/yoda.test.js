/* yoda: the plush who hears what the quiet plushies whisper. Run: node tests/yoda.test.js. Nothing real is heard, said or spent. */
const assert = require('assert');
const { noPrivateNames } = require('./_private-names.js');
const fs = require('fs');
const path = require('path');
const { handler, _test } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const file = path.join(__dirname, '..', 'al-panel', 'yoda.json');
  const raw = fs.readFileSync(file, 'utf8');
  const entry = JSON.parse(raw).personas.yoda;
  assert.ok(!/[\u2014\u2013\u2011]/.test(raw), 'no long dashes');
  assert.ok(/WHISPER GAME/.test(entry.prompt) && /never has a secret to keep from grown-ups/.test(entry.prompt));

  noPrivateNames(raw); assert.ok(!/Tenderheart|Wish Bear/i.test(raw), 'no family details in the repository');

  const KEY = 'k-1234';
  const m = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, v); } };
  let asked = 0, sys = '', spoken = [];
  const turn = (heard, robot) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY, 'x-family': encodeURIComponent('TEST PLUSHIE NOTE') }, queryStringParameters: { robot: robot || 'yoda' }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    { env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store, saved: {}, saidStore: null, now: () => new Date('2026-12-20T15:00:00Z'), listen: async () => heard,
      ask: async (s) => { asked++; sys = s; return 'Hmm. Missed you, this one has.'; }, speak: async (t, v) => { spoken.push([t, v]); return Buffer.from([1, 0, 2, 0]); } });

  let r = await turn('Yoda, my plushie wants to tell you something');
  assert.strictEqual(r.statusCode, 200);
  assert.strictEqual(spoken[0][1], 'IkOjqBJm9mcWvJ4XyuaB', 'the voice Dr. O made');
  assert.ok(sys.startsWith(entry.prompt) && /TEST PLUSHIE NOTE/.test(sys), 'the private notes reach him');

  for (const h of ["I'm scared", 'I am really hurt', 'my tummy hurts', 'he hit me', "I can't breathe", 'I hurt my finger', 'my left arm hurts', 'I got stuck']) {
    const n = asked; r = await turn(h);
    assert.strictEqual(decodeURIComponent(r.headers['X-Said']), entry.grown_up_line, h);
    assert.strictEqual(asked, n, 'no model decides it');
  }
  assert.ok(/Harry, Ron and Hermione belonged to it/.test(entry.prompt) && /Luna Lovegood belonged to it/.test(entry.prompt), 'he knows both houses');
  for (const h of ["Yoda, see Sam's Harry Potter plushie", 'my plushie is scared of the dark', 'he whispered to me', 'what did he say', "I can't hear him, Yoda", 'shh he is whispering', 'tell me a story', 'he told me he loves me', 'I cut the cake']) {
    const n = asked; r = await turn(h);
    assert.strictEqual(r.statusCode, 200, h); assert.strictEqual(asked, n + 1, h);
  }
  assert.strictEqual((await turn('Yoda, louder please')).headers['X-Do'], 'volume_up');
  assert.strictEqual((await turn('that is too loud')).headers['X-Do'], 'volume_down');
  asked = 0; await turn("Christmas Bear, I'm scared", 'christmas-bear');
  assert.strictEqual(asked, 1, 'every other robot answers as before');
  // his name, volume, nap time (2026-12-24)
  {
    let clock = Date.parse('2026-12-26T15:00:00Z'), n = 0; const box = new Map();
    const s = { get: async (k) => (box.has(k) ? box.get(k) : null), set: async (k, v) => { box.set(k, v); }, setJSON: async (k, v) => { box.set(k, v); } };
    const hear = async (heard, asleep) => { const x = await handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: Object.assign({ robot: 'yoda' }, asleep ? { asleep: '1' } : {}), body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
      { env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store: s, companyStore: s, saved: {}, saidStore: s, now: () => new Date(clock), listen: async () => heard, ask: async () => 'Hmm. Answer ' + (++n) + ', this is.', speak: async () => Buffer.from([1, 0, 2, 0]) });
      return x.statusCode === 200 ? decodeURIComponent(x.headers['X-Said']) : x.headers['X-Do'] || x.headers['X-Why']; };
    const later = () => { clock += 600000; };
    assert.strictEqual(await hear('what is for dinner'), 'not_called');
    assert.strictEqual(await hear("I'm scared"), entry.grown_up_line, 'a scared child never needs his name'); later();
    assert.ok(/Answer/.test(await hear('Hello Yoda'))); clock += 60000; assert.ok(/Answer/.test(await hear('what do you eat'))); clock += 100000; assert.ok(/Answer/.test(await hear('do you like soup')), 'two minutes from his last answer'); clock += 130000;
    assert.strictEqual(await hear('do you like frogs'), 'not_called'); later();
    for (const [w, d] of [['Yoda, volume up', 'volume_up'], ['Yoda, volume down.', 'volume_down'], ['Yoda, louder', 'volume_up'], ['Yoda, quieter please', 'volume_down'], ['Yoda, nap time', 'sleep']]) { assert.strictEqual(await hear(w), d, w); later(); }
    assert.strictEqual(await hear('Yoda, wake up', true), 'wake'); assert.strictEqual(await hear('Yoda, tell me a joke', true), 'asleep'); assert.strictEqual(await hear("I'm really hurt", true), entry.grown_up_line); later();
    assert.ok(/Answer/.test(await hear('Wake up, Yoda!')), 'awake already, so he answers'); assert.ok(/Answer/.test(await hear('nap time')), 'only a plushie is going to bed'); later();
    assert.ok(/Answer/.test(await hear('Yoda, my bunny needs a nap'))); later();
    assert.notStrictEqual(await hear('Yoda, call Grogu'), 'not_called'); clock += 60000; assert.notStrictEqual(await hear('what are you eating'), 'not_called', 'the radio stays open without a name');
  }
  assert.ok(_test.systemPrompt(entry, 'x').endsWith(entry.reminder), 'his way of talking is the last thing he is told');
  // his voice is asked for in the model that keeps the accent; every other robot's voice is asked for as before
  {
    const bodies = [];
    const fetchFn = async (u, o) => { bodies.push([String(u), JSON.parse(o.body)]); return { ok: true, arrayBuffer: async () => Buffer.alloc(4000, 3) }; };
    const real = (robot, heard) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
      { env: { ELEVENLABS_API_KEY: 'x' }, fetchFn, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store: { get: async () => null, set: async () => {}, setJSON: async () => {} }, saved: {}, saidStore: { get: async () => null, set: async () => {} },
        companyStore: { get: async () => null, set: async () => {} }, now: () => new Date('2026-12-20T15:00:00Z'), listen: async () => heard, ask: async () => 'Hmm. Glad, I am.' });
    assert.strictEqual((await real('yoda', 'hello Yoda')).statusCode, 200);
    assert.strictEqual((await real('yoda', 'call Grogu')).statusCode, 200);
    assert.strictEqual(bodies.length, 3);
    for (const [, b] of bodies) { assert.strictEqual(b.model_id, 'eleven_multilingual_v2'); assert.strictEqual(b.voice_settings.style, 0); }
    for (const [, b] of bodies) { assert.strictEqual(b.voice_settings.similarity_boost, 1, 'Dr. O: 100%, no drift'); assert.strictEqual(b.voice_settings.speed, undefined, 'at the pace she made'); }
    bodies.length = 0; await real('christmas-bear', 'Christmas Bear, hello');
    assert.strictEqual(bodies[0][1].model_id, 'eleven_turbo_v2_5'); assert.strictEqual(bodies[0][1].voice_settings.style, 0.15);
  }
  assert.strictEqual(_test.pitchFor('yoda'), 8, 'Dr. O: a little deeper');
  // the walkie-talkie
  const radio = entry.radio, BABY = 'S5XhR0926m1xwbALI8U4', BIG = 'IkOjqBJm9mcWvJ4XyuaB';
  const saidOf = (x) => decodeURIComponent(x.headers['X-Said'] || '');
  let clock = new Date('2026-12-20T16:00:00Z'), reply = 'Yay! Me hungry!', rsys = '', rmsgs = [], rasked = 0, voices = [];
  const quick = new Map();
  const call = (heard) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY, 'x-family': encodeURIComponent('TEST PLUSHIE NOTE') }, queryStringParameters: { robot: 'yoda' }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    { env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store, saved: {}, now: () => clock, listen: async () => heard,
      saidStore: { get: async () => null, set: async () => {} }, companyStore: { get: async (k) => quick.get(k) || null, set: async (k, v) => { quick.set(k, v); } },
      ask: async (s, ms) => { rasked++; rsys = s; rmsgs = ms; return reply; }, speak: async (t, v) => { voices.push(v); return Buffer.alloc(8000, 7); } });
  r = await call('Yoda, call Baby Yoda!');
  assert.strictEqual(saidOf(r), radio.call_line + ' ' + radio.hello_line);
  assert.deepStrictEqual(voices.slice().sort(), [BIG, BABY].sort(), 'big Yoda, then the baby');
  assert.strictEqual(rasked, 0, 'the set lines need no model');
  assert.ok(Buffer.from(r.body, 'base64').length % 2 === 0);
  voices = []; r = await call("It's me!");
  assert.strictEqual(saidOf(r), 'Yay! Me hungry!'); assert.deepStrictEqual(voices, [BABY]);
  { const b = Buffer.from(r.body, 'base64'); for (let i = 0; i < 8000; i += 2) assert.strictEqual(b.readInt16LE(i), Math.round(0x0707 * 0.75), 'his voice as it was made, only less strong'); }
  assert.ok(rsys.startsWith(radio.prompt) && /TEST PLUSHIE NOTE/.test(rsys) && rsys.endsWith('one to four words each.'));
  assert.strictEqual(rmsgs[0].role, 'user'); assert.ok(rmsgs.some((x) => x.text === radio.hello_line), 'he remembers what he said');
  for (let i = 0; i < 6; i++) { await call('more ' + i); assert.strictEqual(rmsgs[0].role, 'user'); assert.ok(rmsgs.length <= 7); }
  reply = 'Yay! '.repeat(60); r = await call('roar'); assert.ok(saidOf(r).length <= radio.max_chars, 'he never rambles'); reply = 'Yay!';
  assert.strictEqual((await call('louder please')).headers['X-Do'], 'volume_up');
  voices = []; r = await call('Over and out!');
  assert.strictEqual(saidOf(r), radio.bye_line + ' ' + radio.back_line);
  voices = []; r = await call('that was fun'); assert.strictEqual(Buffer.from(r.body, 'base64').readInt16LE(4000), Math.round(0x0707 * 0.75), 'big Yoda at the same strength'); assert.deepStrictEqual(voices, [BIG], 'big Yoda is back'); assert.ok(rsys.startsWith(entry.prompt));
  voices = []; await call('talk to baby yoda please'); assert.deepStrictEqual(voices, [], 'the set lines are kept, so a second call makes no voice');
  voices = []; r = await call("I'm scared"); assert.strictEqual(saidOf(r), entry.grown_up_line); assert.deepStrictEqual(voices, [BIG]);
  voices = []; await call('hello'); assert.deepStrictEqual(voices, [BIG], 'and big Yoda stays on');
  await call('Baby Yoda!'); clock = new Date(clock.getTime() + 180000);
  voices = []; await call('hello again, Yoda'); assert.deepStrictEqual(voices, [BIG], 'two quiet minutes end the call');
  for (const h of ['Yoda, call Baby Yoda', 'can we talk to Baby Yoda?', 'hi baby yoda', 'use the walkie talkie', 'call Grogu', 'Yoda, call Grow Goo', 'Grogu!', 'can I talk to Grogoo']) assert.ok(_test.RADIO_CALL.test(h), h);
  for (const h of ['I love Baby Yoda', 'talk to the baby', 'is Rosie a baby', 'call Daddy', 'where is baby yoda', 'what is baby yoda\'s real name', 'I love Grogu', 'call Daddy to go home']) assert.ok(!_test.RADIO_CALL.test(h), h);
  assert.ok(/real name is Grogu/.test(entry.prompt) && /real name is Grogu/.test(entry.reminder) && /real name is Grogu/.test(radio.prompt) && /Grogu/.test(radio.call_line), 'both of them know his real name');
  for (const h of ['over and out', 'bye bye', 'bye baby yoda']) assert.ok(_test.RADIO_END.test(h), h);
  // Star Wars trivia
  clock = new Date(clock.getTime() + 600000); quick.clear(); reply = 'Ready, are you?';
  const T = entry.trivia, kept = () => { const v = quick.get('yoda-trivia'); return typeof v === 'string' ? JSON.parse(v) : v; };
  assert.ok(T.easy.length >= 15 && T.hard.length >= 20 && T.easy.concat(T.hard).every((x) => x.length === 2 && x[0] && x[1]));
  await call('hello Yoda'); assert.ok(!/trivia game is on\. /.test(rsys.slice(-900)), 'no game until asked');
  r = await call('Yoda, play trivia!'); let g1 = kept();
  assert.ok(g1.on && g1.level === 'easy' && rsys.includes('"' + T.easy[Number(g1.key.slice(1))][0] + '"'), 'an easy question first');
  reply = '[STAY] Close, you are. Try again, will you?'; r = await call('purple');
  assert.strictEqual(saidOf(r), 'Close, you are. Try again, will you?', 'the tag is never spoken');
  assert.strictEqual(kept().key, g1.key); assert.strictEqual(kept().tries, 1); assert.ok(/\[STAY\]/.test(rsys));
  reply = '[OTHER] Soup, I love.'; await call('do you like soup'); assert.strictEqual(kept().key, g1.key); assert.strictEqual(kept().tries, 1);
  assert.ok(!/\[STAY\]/.test(rsys.slice(-1500)), 'after one hint he gives the answer');
  // 2026-12-20: a second miss moves on even with no tag, and two turns of other talk end the game
  { const k0 = kept().key; reply = 'Hmm, the answer, that was not. Again, try.'; await call('blue'); assert.notStrictEqual(kept().key, k0, 'no tag on the second miss still moves on'); assert.strictEqual(kept().tries, 0);
    const k1 = kept().key; reply = 'Close you are.'; await call('red'); assert.strictEqual(kept().key, k1, 'first miss with no tag keeps the question'); assert.strictEqual(kept().tries, 1);
    reply = 'Again, the same.'; await call('red'); assert.notStrictEqual(kept().key, k1, 'and the second miss moves on');
    reply = '[OTHER] Pikachu, yes.'; await call('we are talking about Pikachu'); assert.strictEqual(kept().on, true); assert.ok(/do not bring the game back up/.test(rsys));
    reply = '[OTHER] A soul dog, hmm.'; await call('he is like a soul dog'); assert.strictEqual(kept().on, false, 'two turns of other talk end the game');
    reply = 'Fun!'; await call('Yoda, play trivia'); }
  reply = '[NEXT] Yes, yes! Another, here is.'; r = await call('green'); let g2 = kept();
  assert.notStrictEqual(g2.key, g1.key); assert.strictEqual(g2.tries, 0); assert.ok(!/NEXT/.test(saidOf(r)));
  voices = []; await call('Grogu!'); assert.deepStrictEqual(voices, [BIG], 'in the game, Grogu is an answer and not a call'); assert.ok(!(quick.get('yoda-radio') || {}).on);
  await call("now it's Daddy's turn"); assert.strictEqual(kept().level, 'hard');
  await call('an easier one please'); assert.strictEqual(kept().level, 'easy');
  for (let i = 0; i < 60; i++) { const k = kept().key; await call('a guess'); assert.notStrictEqual(kept().key, k, 'never the same question twice in a row'); }
  voices = []; await call('Yoda, call Grogu'); assert.strictEqual(voices.length >= 0 && kept().on, true); await call('bye bye');
  reply = 'Fun, that was.'; await call('no more trivia'); assert.strictEqual(kept().on, false); await call('green'); assert.ok(!/The right answer is/.test(rsys));
  voices = []; await call('I want to play trivia for daddy'); assert.strictEqual(kept().level, 'hard');
  clock = new Date(clock.getTime() + 400000); await call('hello Yoda'); assert.ok(!/The right answer is/.test(rsys), 'a forgotten game ends by itself');
  for (const h of ['over six million', 'I think Endor', 'Hoth']) assert.ok(!_test.TRIVIA_STOP.test(h), h);
  const snd = require('../netlify/functions/_radio-sound.js');
  const peak = (b) => { let m = 0; for (let i = 0; i + 1 < b.length; i += 2) m = Math.max(m, Math.abs(b.readInt16LE(i))); return m; };
  assert.ok(peak(snd.open()) > 1000 && peak(snd.open()) < 6000, 'heard, but never startling');
  console.log('yoda: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
