/* The robot ID and key, tested with stand-ins: no website, no voice company and no AI is called. Run: node tools/test-robot-units.js */
const assert = require('assert');
delete process.env.SUPABASE_SERVICE_ROLE_KEY;
const head = require('../netlify/functions/head-talk.js').handler;
const make = require('../netlify/functions/robot-units.js').handler;

function memory() {
  const m = new Map();
  return { m, get: async (k, o) => { const v = m.get(k); return v === undefined ? null : o && o.type === 'json' ? JSON.parse(v) : v; }, set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, JSON.stringify(v)); },
    list: async ({ prefix }) => ({ blobs: [...m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) }) };
}
const quickPlace = () => { const m = new Map(); return { m, get: async (k) => m.get(k) || null, set: async (k, v) => { m.set(k, v); } }; };
const unitStore = memory(), store = memory(), companyStore = quickPlace(), env = { SUN_DEVICE_KEY: 'home-code' };
const asked = [];
let at = Date.parse('2026-12-29T15:00:00Z'), hears = '';
const deps = () => ({ env, unitStore, store, companyStore, saidStore: { all: async () => ({}), set: async (r, v) => { store.m.set('SHARED-SAID-' + r, v.text); } }, saved: {}, now: () => new Date(at),
  listen: async () => hears, ask: async (sys, msgs) => { asked.push({ sys, msgs }); return 'Hello there number ' + asked.length + '.'; }, speak: async () => Buffer.alloc(32000), director: async () => ({ seats: [{ id: 'astro', alive: true }] }) });
const say = (words, headers, q = { robot: 'astri' }) => { hears = words; at += 10000; return head({ httpMethod: 'POST', headers, queryStringParameters: q, body: Buffer.alloc(20000).toString('base64'), isBase64Encoded: true }, deps()); };
const admin = async (body, code = 'home-code', who) => { const r = await make({ httpMethod: 'POST', headers: { 'x-sun-key': code }, body: JSON.stringify(body) }, Object.assign({ env, unitStore }, who)); return { status: r.statusCode, ...JSON.parse(r.body) }; };
const H = (u) => ({ 'x-robot-id': u.id, 'x-robot-key': u.key });

(async () => {
  const home = { 'x-sun-key': 'home-code' };
  store.m.set('twins-family', 'PRIVATE FAMILY NOTES');

  const A = await admin({ action: 'make', robot: 'astri' }), B = await admin({ action: 'make', robot: 'astri' });
  assert.match(A.id, /^astri-[2-9a-hjkmnp-z]{8}$/); assert.match(A.key, /^rk_[a-f0-9]{48}$/); assert.notStrictEqual(A.id, B.id); assert.notStrictEqual(A.key, B.key);
  assert(![...unitStore.m.values()].some((v) => v.includes(A.key)), 'the key itself is never kept');
  assert.strictEqual((await admin({ action: 'make', robot: 'astri' }, 'wrong')).status, 401);
  assert.strictEqual((await admin({ action: 'make', robot: 'nobody' })).status, 404);
  const tester = { env: {}, loadCfg: async () => ({ sun_testers: [{ id: 'x', hash: require('../netlify/functions/_gc-config.js').hash('tester-code') }] }) };
  assert.strictEqual((await admin({ action: 'make', robot: 'astri' }, 'tester-code', tester)).status, 403);

  let r = await say('my name is Maple', H(A)); assert.strictEqual(r.statusCode, 200, r.body);
  assert(!asked[0].sys.includes('PRIVATE FAMILY'), 'a sold robot is never told the family notes');
  await say('what is my name', H(A)); assert(JSON.stringify(asked[1].msgs).includes('Maple'), 'A remembers A');
  await say('what is my name', H(B)); assert(!JSON.stringify(asked[2].msgs).includes('Maple'), 'B does not know what A was told');
  await say('what is my name', home); assert(!JSON.stringify(asked[3].msgs).includes('Maple')); assert(asked[3].sys.includes('PRIVATE FAMILY'), 'the home robot is as before');
  assert([...store.m.keys()].some((k) => k === 'home/' + A.id + '/astri-chat') && store.m.has('astri-chat'));
  assert.strictEqual(store.m.get('home/' + A.id + '/astri-day-2026-12-29'), '2'); assert.strictEqual(store.m.get('astri-day-2026-12-29'), '1');
  assert(store.m.get('SHARED-SAID-astri').endsWith('4.'), 'only the home robot writes on the shared list');
  assert([...companyStore.m.keys()].every((k) => k.length <= 30), [...companyStore.m.keys()].join());

  r = await say('Hello there number 3.', H(B)); assert.strictEqual(r.headers['X-Why'], 'own_voice', 'a sold robot still knows its own voice');
  r = await say('Astro, do you like trains', H(A)); assert.strictEqual(r.statusCode, 200, 'a robot at home does not silence a sold one');
  r = await say('Astro, do you like trains', home); assert.strictEqual(r.statusCode, 204);
  await say('hello', H(A), { robot: 'astra' }); assert([...store.m.keys()].every((k) => !k.includes('/astra-')), 'a board cannot ask to be another robot');
  r = await say('', H(A), { robot: 'astri', fireside: 'poll' }); assert.strictEqual(r.headers['X-Every'], '3600');
  assert.strictEqual((await say('', H(A), { robot: 'astri', peers: '1' })).statusCode, 404);
  await say('', H(A), { robot: 'astri', line: 'hello' }); assert([...store.m.keys()].some((k) => k.startsWith('line-')), 'fixed lines are shared');

  for (const bad of [{ 'x-robot-id': A.id }, { 'x-robot-key': A.key }, { 'x-robot-id': A.id, 'x-robot-key': B.key }, { 'x-robot-id': 'astri-22222222', 'x-robot-key': A.key }, { 'x-robot-id': '../x', 'x-robot-key': A.key }, Object.assign({ 'x-robot-id': A.id, 'x-robot-key': B.key }, home), {}])
    assert.strictEqual((await say('hello', bad)).statusCode, 401, JSON.stringify(Object.keys(bad)));
  assert.strictEqual((await head({ httpMethod: 'POST', headers: H(A), queryStringParameters: {} }, Object.assign(deps(), { unitStore: { get: async () => { throw new Error('down'); } } }))).statusCode, 503);

  await admin({ action: 'off', id: A.id }); assert.strictEqual((await say('hello', H(A))).statusCode, 403); assert.strictEqual((await say('hello', H(B))).statusCode, 200);
  await admin({ action: 'on', id: A.id }); assert.strictEqual((await say('hello', H(A))).statusCode, 200);
  const A2 = await admin({ action: 'new_key', id: A.id }); assert.strictEqual((await say('hello', H(A))).statusCode, 401); assert.strictEqual((await say('hello', H(A2))).statusCode, 200);

  const T = await admin({ action: 'make', robot: 'astro', with: B.id }); assert.strictEqual(T.status, 200, JSON.stringify(T));
  assert.strictEqual((await admin({ action: 'make', robot: 'astro', with: B.id })).status, 409); assert.strictEqual((await admin({ action: 'make', robot: 'astro', with: 'astri-22222222' })).status, 404);
  const Q = { robot: 'astro' }; await say('good evening little one', H(T), Q); const line = 'Hello there number ' + asked.length + '.';
  await say(line, H(B)); assert(asked[asked.length - 1].msgs.slice(-1)[0].text.includes('Astro is right beside you'), 'twins who live together know each other');
  assert.strictEqual((await say('Astro, do you like trains', H(B))).statusCode, 204, 'and leave each other their turn'); assert.strictEqual((await say('Astro, do you like trains', H(A2))).statusCode, 200);
  const l = await admin({ action: 'list' }); assert.strictEqual(l.robots.length, 3); assert(!JSON.stringify(l).includes('hash'));
  console.log('robot IDs and keys: all checks passed (' + asked.length + ' stand-in answers)');
})().catch((e) => { console.error(e); process.exit(1); });
