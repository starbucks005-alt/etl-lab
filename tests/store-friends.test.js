// BRING A FRIEND (netlify/functions/store-friends.js): people in the same link see each other and what they type; nobody else does.
const assert = require('assert');
const fn = require('../netlify/functions/store-friends.js');
const mem = new Map();
const store = { list: async ({ prefix }) => ({ blobs: [...mem.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) }),
  get: async (k) => (mem.has(k) ? JSON.parse(mem.get(k)) : null), setJSON: async (k, v) => { mem.set(k, JSON.stringify(v)); } };
let t = 1000000;
const call = (b) => fn.handler({ httpMethod: 'POST', headers: {}, body: JSON.stringify(b) }, {}, { store, skipOrigin: true, now: () => t }).then((r) => ({ code: r.statusCode, ...JSON.parse(r.body) }));
(async () => {
  const A = { code: 'abcd1234', id: 'aaaaaaaa', name: 'Terry', floor: 'lobby', x: 1, z: 2, yaw: 0 };
  const B = { code: 'abcd1234', id: 'bbbbbbbb', name: 'Pookie', floor: 'lobby', x: 5, z: -3, yaw: 1 };
  assert.deepStrictEqual((await call(A)).people, []);
  t += 1000; let r = await call({ ...B, say: 'Hi! Meet me by Ted' });
  assert.strictEqual(r.people.length, 1); assert.strictEqual(r.people[0].name, 'Terry');
  t += 1000; r = await call({ ...A, since: 0 });
  assert.strictEqual(r.people[0].name, 'Pookie'); assert.strictEqual(r.people[0].x, 5);
  assert.strictEqual(r.said.length, 1); assert.strictEqual(r.said[0].text, 'Hi! Meet me by Ted');
  r = await call({ ...A, since: r.said[0].at }); assert.strictEqual(r.said.length, 0, 'nothing twice');
  assert.deepStrictEqual((await call({ ...A, code: 'zzzz9999' })).people, [], 'another link sees nobody');
  t += 25000; assert.deepStrictEqual((await call(A)).people, [], 'someone gone 20 seconds is left out');
  assert.strictEqual((await call({ ...A, code: 'BAD' })).code, 400);
  const blocked = await fn.handler({ httpMethod: 'POST', headers: { origin: 'https://evil.example' }, body: '{}' }, {}, { store });
  assert.strictEqual(blocked.statusCode, 403);
  for (let i = 0; i < 6; i++) await call({ ...A, id: 'pppppp' + i + 'x', name: 'P' + i });
  assert.ok((await call({ ...A, id: 'qqqqqqqq' })).full, 'six a group');
  console.log('store-friends: ok');
})().catch((e) => { console.error(e); process.exit(1); });
