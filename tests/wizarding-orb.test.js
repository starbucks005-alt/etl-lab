/* wizarding-orb: the crystal orb that wakes by touch and places a child in a house. Run: node tests/wizarding-orb.test.js. Nothing real is heard, said or spent. */
const assert = require('assert');
const { noPrivateNames } = require('./_private-names.js');
const fs = require('fs');
const path = require('path');
const { handler } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const raw = fs.readFileSync(path.join(__dirname, '..', 'al-panel', 'wizarding-orb.json'), 'utf8');
  const entry = JSON.parse(raw).personas['wizard-orb'];
  assert.ok(!/[\u2014\u2013\u2011]/.test(raw), 'no long dashes');
  assert.ok(!/plainly|David/i.test(raw));
  noPrivateNames(raw);      // family names come from the board
  assert.ok(/Harry Potter books and movies/.test(entry.prompt) && /every age/.test(entry.prompt), 'Harry Potter in every visit, for every age (Dr. O)');
  assert.ok(/Professor Moonwhistle/.test(entry.prompt) && entry.name === 'Professor Moonwhistle', 'his name, chosen by Dr. O');
  assert.ok(/exactly three questions/.test(entry.prompt) && /never at random/.test(entry.prompt), 'three questions, a house chosen from the answers');

  const KEY = 'k-1234';
  const m = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, v); } };
  let clock = new Date('2026-12-22T18:00:00Z').getTime();
  let reply = '', sys = '', msgs = [], spoken = [];
  const deps = () => ({ env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store, saved: {}, saidStore: null, now: () => new Date(clock),
    ask: async (s, ms) => { sys = s; msgs = ms; return reply; }, speak: async (t, v) => { spoken.push([t, v]); return Buffer.alloc(4000, 1); } });
  const touch = () => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot: 'wizard-orb', touch: '1' }, body: '', isBase64Encoded: true }, deps());
  const turn = (heard, said) => { reply = said; return handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot: 'wizard-orb' }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    Object.assign(deps(), { listen: async () => heard })); };

  // a touch: the greeting, in the voice Dr. O chose
  let r = await touch();
  assert.strictEqual(r.statusCode, 200);
  assert.strictEqual(decodeURIComponent(r.headers['X-Said']), 'Ah, I feel a bit of magic in you. Say your name.');
  assert.strictEqual(spoken[0][1], '8ZBQD0m1R6EIchgSltwB');
  // a touch always starts a visit (the board sends one only while the orb is asleep), so a touch right after a visit or a restart is never silent
  r = await touch();
  assert.strictEqual(r.statusCode, 200);

  // the visit: name, age, three questions. Nothing is forgotten along the way.
  r = await turn('My name is Pip', 'Welcome, Pip! How old are you?');
  assert.ok(msgs.some((x) => /magic in you/.test(x.text)), 'he knows he asked for the name');
  await turn('I am seven', 'Answer me three questions, and I will place you in your house. Would you rather fly a dragon or read a secret book?');
  await turn('fly the dragon', 'How brave! What would you do if you found a secret door?');
  r = await turn('go through it', 'Splendid! Last one: would you rather lead the way or help a friend?');
  assert.ok(msgs.some((x) => /Pip/.test(x.text)), 'the name is still there by the third question');
  assert.ok(Number(r.headers['X-Visit']) >= 8, 'the board is told how much of the visit he saw');
  clock += 240000;      // four quiet minutes: still the same visit
  await turn('are you still there', 'I am, Pip. Last question coming.');
  assert.ok(msgs.some((x) => /Pip/.test(x.text)), 'four quiet minutes do not wipe the name');
  assert.ok(!r.headers['X-House']);
  r = await turn('lead the way', 'Gryffindor! Your house wears red and gold. [HOUSE: red]');
  assert.strictEqual(r.statusCode, 200);
  assert.strictEqual(r.headers['X-House'], 'red', 'the board is told the house');
  assert.ok(!/HOUSE/.test(decodeURIComponent(r.headers['X-Said'])), 'the tag is never spoken');
  assert.ok(!/HOUSE/.test(spoken[spoken.length - 1][0]));

  // after that, the house stays, and a second tag cannot change it
  r = await turn('sort me again!', 'The orb has spoken, little one. [HOUSE: green]');
  assert.strictEqual(r.headers['X-House'], 'red');
  assert.ok(/already in the Gryffindor house/.test(sys));

  // two quiet minutes: the visit is over, and a new touch starts fresh with no name and no house
  clock += 301000;
  r = await touch();
  assert.strictEqual(r.statusCode, 200);
  r = await turn('hello', 'Welcome! How old are you?');
  assert.ok(!msgs.some((x) => /Pip/.test(x.text)), 'the last child is forgotten');
  assert.ok(!r.headers['X-House'] && !/already in the/.test(sys));

  // his home grows: a new room is kept across visits and never shown again as new, and the tag is never spoken
  r = await turn('tell me about your home', 'Come and see my new observatory, under a dome of glass. [ROOM: observatory]');
  assert.ok(!/ROOM/.test(decodeURIComponent(r.headers['X-Said'])));
  assert.deepStrictEqual(m.get('wizard-orb-rooms'), ['observatory']);
  clock += 301000;
  await touch();
  r = await turn('what is your home like', 'Today I made a potion kitchen. [ROOM: potion kitchen]');
  assert.ok(/already shown visitors[^.]*observatory/.test(sys), 'he knows the rooms from the last visit');
  assert.deepStrictEqual(m.get('wizard-orb-rooms'), ['observatory', 'potion kitchen']);

  // every other robot is untouched: a touch means nothing to one without a touch line
  r = await handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot: 'yoda', touch: '1' }, body: '', isBase64Encoded: true }, deps());
  assert.strictEqual(r.statusCode, 400, 'no sound and no touch line: too short, as before');
  console.log('wizarding-orb: ok');
})().catch((e) => { console.error(e); process.exit(1); });
