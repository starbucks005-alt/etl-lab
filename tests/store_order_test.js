// An order from the store: NEW ORDER in the subject, a private copy saved before the email, and never lost when the email fails (Dr. O, 2026-12-29).
// Run: node tests/store_order_test.js
const assert = require('assert'), { handler } = require('../netlify/functions/rent-request.js');
const H = { origin: 'https://emerging-tech-lab.com' };
const run = async (body, o = {}) => {
  const log = [], files = {}, store = { set: async (k, v) => { log.push('save'); if (o.noStore) throw new Error('store down'); files[k] = v; } };
  let mail = null; const fetchFn = async (u, q) => { log.push('mail'); mail = JSON.parse(q.body); if (o.throws) throw new Error('net'); return { ok: !o.mailStatus, status: o.mailStatus || 200 }; };
  const r = await handler({ httpMethod: 'POST', headers: o.headers || H, body: JSON.stringify(body) }, null, { store, fetchFn, env: o.noKey ? {} : { RESEND_API_KEY: 'k' }, now: () => new Date('2026-12-30T00:02:11Z') });
  return { status: r.statusCode, j: JSON.parse(r.body), mail, log, files, names: Object.keys(files), text: Object.values(files)[0] || '' };
};
const who = { kind: 'contact', name: 'Zoë Test', email: 'a@b.com', notes: 'Hello\nthere', website: '' };
(async () => {
  let r = await run({ ...who, interest: 'ORDER: Neva; One talking base' });
  assert.deepStrictEqual([r.status, r.j], [200, { ok: true, emailed: true, saved: true }]); assert.strictEqual(r.mail.subject, 'NEW ORDER: Neva; One talking base');
  assert.deepStrictEqual(r.log, ['save', 'mail', 'save']); assert.strictEqual(r.names.length, 1); assert(/^2026-12-29_19-02-11_Zoe-Test_\w+\.txt$/.test(r.names[0]), r.names[0]);
  ['Zoë Test', 'a@b.com', 'Order: Neva; One talking base', 'Hello\nthere', 'Email to Dr. O: sent'].forEach((x) => assert(r.text.includes(x), x)); assert(/copy of this order is saved/.test(r.mail.html) && !/Netlify Forms/.test(r.mail.html)); assert.strictEqual(r.mail.reply_to, 'a@b.com');
  r = await run({ ...who, interest: 'FOOD ORDER, $12 a box: Pizza; Tacos' }); assert.strictEqual(r.mail.subject, 'NEW ORDER: Food, $12 a box: Pizza; Tacos'); assert(r.j.saved);
  // the email fails, the copy is safe: the shopper is told it went through, and the copy says the email failed
  for (const o of [{ mailStatus: 500 }, { throws: 1 }, { noKey: 1 }]) { r = await run({ ...who, interest: 'ORDER: Bex' }, o); assert.deepStrictEqual([r.status, r.j], [200, { ok: true, emailed: false, saved: true }]); assert(/FAILED/.test(r.text)); }
  // no copy, but the email goes: it counts, and the email says it is the only record
  r = await run({ ...who, interest: 'ORDER: Bex' }, { noStore: 1 }); assert.deepStrictEqual([r.status, r.j.saved], [200, false]); assert(/only record of this order/.test(r.mail.html));
  r = await run({ ...who, interest: 'ORDER: Bex' }, { noStore: 1, mailStatus: 500 }); assert.strictEqual(r.status, 502);
  // everything else keeps its subject and is not saved as an order
  for (const [b, sub] of [[{ interest: 'QUOTE, Bring Your Treasures to Life: A bear' }, 'Showroom inquiry: QUOTE, Bring Your Treasures to Life: A bear'], [{ interest: 'Tell me when ready: Cupcake, $12' }, 'Showroom inquiry: Tell me when ready: Cupcake, $12'], [{ interest: 'Rent Astri (Tea party)' }, 'Showroom inquiry: Rent Astri (Tea party)'],
    [{ kind: 'notify', interest: 'LumVivo' }, 'Notify when ready: LumVivo'], [{ kind: undefined, robot: 'Ted', date: 'May 2', place: 'Dayton' }, 'Rental request: Ted, May 2, Dayton']]) { r = await run({ ...who, ...b }); assert.strictEqual(r.mail.subject, sub); assert.deepStrictEqual([r.log, r.j], [['mail'], { ok: true, emailed: true }]); }
  // the bot trap and the same-site check
  r = await run({ ...who, interest: 'ORDER: Bex', website: 'x' }); assert.deepStrictEqual([r.status, r.log], [200, []]);
  r = await run({ ...who, interest: 'ORDER: Bex' }, { headers: { origin: 'https://elsewhere.com' } }); assert.deepStrictEqual([r.status, r.log], [403, []]);
  console.log('store order: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
